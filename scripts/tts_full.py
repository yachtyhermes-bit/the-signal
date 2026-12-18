#!/usr/bin/env python3
"""Generate full-length article audio (no 5,000-char truncation).

edge-tts caps each request at ~5k chars; long articles were being cut off.
This splits on sentence boundaries, synthesises each part, and concatenates.

Usage: python3 scripts/tts_full.py <slug> [<slug> ...]
Writes public/audio/<slug>.mp3 and (with --upload) R2 v2/<slug>.mp3.
"""
import asyncio
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, '/home/chino/thesignal/scripts')
from tts_text import strip_nonprose  # noqa: E402

import edge_tts  # noqa: E402

VOICE = 'en-US-AndrewNeural'
PART = 4200
POSTS = '/home/chino/thesignal/articles/posts'
AUDIO = '/home/chino/thesignal/public/audio'
TMP = '/tmp/tts-parts'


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


async def synth(text, path):
    c = edge_tts.Communicate(text, VOICE)
    with open(path, 'wb') as f:
        async for ch in c.stream():
            if ch['type'] == 'audio':
                f.write(ch['data'])
    return os.path.getsize(path) > 500


def duration(path):
    try:
        r = subprocess.run(['ffprobe', '-v', 'quiet', '-show_entries', 'format=duration',
                            '-of', 'csv=p=0', path], capture_output=True, text=True)
        return float(r.stdout.strip() or 0)
    except Exception:
        return 0.0


def build(slug):
    text = article_text(slug)
    parts = chunks(text)
    os.makedirs(TMP, exist_ok=True)
    files = []
    for i, p in enumerate(parts, 1):
        fp = os.path.join(TMP, f'{slug}-{i:02d}.mp3')
        asyncio.run(synth(p, fp))
        files.append(fp)
        print(f'  part {i}/{len(parts)}: {len(p)} chars -> {os.path.getsize(fp)//1024} KB')
    out = os.path.join(AUDIO, f'{slug}.mp3')
    with open(out, 'wb') as w:
        for f in files:
            w.write(open(f, 'rb').read())
    print(f'{slug}: {len(text):,} chars, {len(parts)} parts, {os.path.getsize(out)//1024} KB, '
          f'{duration(out)/60:.1f} min')
    return out


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    upload = '--upload' in sys.argv
    for s in args:
        out = build(s)
        if upload:
            r = subprocess.run(['python3', '/home/chino/thesignal/scripts/r2_upload.py', 'tts', s],
                               capture_output=True, text=True)
            print('  upload:', (r.stdout or r.stderr).strip()[:200])
