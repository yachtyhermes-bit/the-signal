#!/usr/bin/env python3
"""Generate full-length article audio (no 5,000-char truncation).

edge-tts caps each request at ~5k chars; long articles were being cut off.
This splits on sentence boundaries, synthesises chunks concurrently (with
retries), and concatenates them in order.

Usage: python3 scripts/tts_full.py <slug> [<slug> ...] [--upload] [--jobs N]
Writes public/audio/<slug>.mp3 and (with --upload) R2 v2/<slug>.mp3.
"""
import asyncio
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, '/home/chino/thesignal/scripts')
from tts_text import strip_nonprose  # noqa: E402

import edge_tts  # noqa: E402

VOICE = 'en-US-AndrewNeural'
PART = 2600
POSTS = '/home/chino/thesignal/articles/posts'
AUDIO = '/home/chino/thesignal/public/audio'
TMP = '/tmp/tts-parts'
CHUNK_CONCURRENCY = 2


def article_text(slug):
    a = json.load(open(os.path.join(POSTS, f'{slug}.json')))
    body = re.sub(r'<[^>]+>', ' ', strip_nonprose(a.get('bodyHtml', '')))
    for x, y in [('&amp;', '&'), ('&lt;', '<'), ('&gt;', '>'), ('&quot;', '"'),
                 ('&#39;', "'"), ('&nbsp;', ' ')]:
        body = body.replace(x, y)
    body = re.sub(r'\s+', ' ', body).strip()
    return f"{a.get('title', '')}. {body}"


def chunks(text, limit=PART):
    sentences = re.split(r'(?<=[.!?])\s+', text)
    out, cur = [], ''
    for s in sentences:
        if len(cur) + len(s) + 1 <= limit:
            cur = f'{cur} {s}'.strip()
        else:
            if cur:
                out.append(cur)
            while len(s) > limit:
                cut = s.rfind(' ', 0, limit)
                cut = cut if cut > 0 else limit
                out.append(s[:cut])
                s = s[cut:].strip()
            cur = s
    if cur:
        out.append(cur)
    return out


def duration(path):
    try:
        r = subprocess.run(['ffprobe', '-v', 'quiet', '-show_entries', 'format=duration',
                            '-of', 'csv=p=0', path], capture_output=True, text=True)
        return float(r.stdout.strip() or 0)
    except Exception:
        return 0.0


async def synth(text, path):
    for attempt in (1, 2, 3):
        try:
            c = edge_tts.Communicate(text, VOICE)
            with open(path, 'wb') as f:
                async for ch in c.stream():
                    if ch['type'] == 'audio':
                        f.write(ch['data'])
            size = os.path.getsize(path) if os.path.exists(path) else 0
            dur = duration(path) if size > 500 else 0
            # A dropped stream can still return a few hundred KB — require roughly
            # normal speech length (~15 chars/sec) so a partial chunk is never accepted.
            min_dur = max(2.0, len(text) / 22.0)
            if size > 500 and dur >= min_dur:
                return True
            print(f'    short chunk ({dur:.0f}s of ~{len(text)/15:.0f}s), retry {attempt}: {path}', flush=True)
        except Exception as e:
            print(f'    retry {attempt} ({type(e).__name__}): {path}', flush=True)
        await asyncio.sleep(3 * attempt)
    return False


async def build_one(slug):
    text = article_text(slug)
    parts = chunks(text)
    os.makedirs(TMP, exist_ok=True)
    os.makedirs(AUDIO, exist_ok=True)
    files = [os.path.join(TMP, f'{slug}-{i:02d}.mp3') for i in range(1, len(parts) + 1)]
    sem = asyncio.Semaphore(CHUNK_CONCURRENCY)

    async def run(p, fp):
        async with sem:
            ok = await synth(p, fp)
            if not ok:
                raise RuntimeError(f'chunk failed: {fp}')

    await asyncio.gather(*(run(p, fp) for p, fp in zip(parts, files)))
    out = os.path.join(AUDIO, f'{slug}.mp3')
    with open(out, 'wb') as w:
        for f in files:
            w.write(open(f, 'rb').read())
    for f in files:
        try:
            os.unlink(f)
        except OSError:
            pass
    print(f'{slug}: {len(text):,} chars, {len(parts)} parts, {os.path.getsize(out)//1024} KB, '
          f'{duration(out)/60:.1f} min', flush=True)
    return out


def build(slug):
    return asyncio.run(build_one(slug))


if __name__ == '__main__':
    args = []
    jobs = 3
    argv = sys.argv[1:]
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == '--jobs':
            jobs = int(argv[i + 1]); i += 2; continue
        if a.startswith('--'):
            i += 1; continue
        args.append(a); i += 1
    upload = '--upload' in sys.argv

    def work(s):
        try:
            build(s)
            if upload:
                r = subprocess.run(['python3', '/home/chino/thesignal/scripts/r2_upload.py', 'tts', s],
                                   capture_output=True, text=True)
                print('  upload:', (r.stdout or r.stderr).strip()[:200], flush=True)
            return s, True
        except Exception as e:
            print(f'FAIL {s}: {type(e).__name__}: {e}', flush=True)
            return s, False

    with ThreadPoolExecutor(max_workers=jobs) as ex:
        results = list(ex.map(work, args))
    bad = [s for s, ok in results if not ok]
    print(f'DONE {len(results)-len(bad)}/{len(results)} ok; failed={bad}')
