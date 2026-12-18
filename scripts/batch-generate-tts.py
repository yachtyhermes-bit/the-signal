#!/usr/bin/env python3
"""Batch generate Andrew TTS for all articles and upload to R2.
Generates all MP3s first (with per-article timeout), then uploads.
"""
import asyncio, edge_tts, json, os, sys, time, glob, re, datetime
# ── shared TTS text extraction (drops the 'Numbers That Matter' stats card) ──
try:
    from tts_text import strip_nonprose  # noqa: E402
except ImportError:  # executed from another cwd
    import sys as _sys
    _sys.path.insert(0, '/home/chino/thesignal/scripts')
    from tts_text import strip_nonprose  # noqa: E402

import urllib.request, urllib.error
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
POSTS_DIR = ROOT / "articles" / "posts"
# Fallback: read credentials from .dev.vars if env vars not set
DEV_VARS = ROOT / ".dev.vars"
if DEV_VARS.exists():
    for _line in DEV_VARS.read_text().splitlines():
        _line = _line.strip()
        if "=" in _line and not _line.startswith("#"):
            _k, _v = _line.split("=", 1)
            _k = _k.strip()
            _v = _v.strip().strip(chr(34)).strip(chr(39))
            if _k == "CLOUDFLARE_API_TOKEN" and not os.environ.get("CLOUDFLARE_API_TOKEN", ""):
                os.environ["CLOUDFLARE_API_TOKEN"] = _v
            if _k == "CLOUDFLARE_ACCOUNT_ID" and not os.environ.get("CLOUDFLARE_ACCOUNT_ID", ""):
                os.environ["CLOUDFLARE_ACCOUNT_ID"] = _v


TMP_DIR = "/tmp/signal-tts"
VOICE = "en-US-AndrewNeural"
MAX_CHARS = 5000
GEN_TIMEOUT = 420  # seconds per article — 5000 chars streams at roughly realtime, so 120s guaranteed a timeout

os.makedirs(TMP_DIR, exist_ok=True)

def _split_text(text, limit=MAX_CHARS - 800):
    """Split on sentence boundaries so no part hits the edge-tts 5k cap."""
    parts, cur = [], ''
    for s in re.split(r'(?<=[.!?])\s+', text):
        if len(cur) + len(s) + 1 <= limit:
            cur = f'{cur} {s}'.strip()
        else:
            if cur:
                parts.append(cur)
            while len(s) > limit:
                cut = s.rfind(' ', 0, limit)
                cut = cut if cut > 0 else limit
                parts.append(s[:cut])
                s = s[cut:].strip()
            cur = s
    if cur:
        parts.append(cur)
    return parts


async def generate_one(slug, text, out_path):
    parts = _split_text(text)
    with open(out_path, "wb") as fout:
        for part in parts:
            communicate = edge_tts.Communicate(part, VOICE)
            async for chunk in communicate.stream():
                if chunk["type"] == "audio":
                    fout.write(chunk["data"])
    if os.path.getsize(out_path) > 500:
        return True
    os.unlink(out_path)
    return False

def _parse_date(value):
    """Parse article date (ISO with Z, tz offset, or date-only) to aware UTC datetime."""
    if not value:
        return None
    value = str(value).strip()
    for fmt in (None, "%Y-%m-%d"):
        try:
            if fmt is None:
                dt = datetime.datetime.fromisoformat(value.replace("Z", "+00:00"))
            else:
                dt = datetime.datetime.strptime(value, fmt)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=datetime.timezone.utc)
            return dt.astimezone(datetime.timezone.utc)
        except ValueError:
            continue
    return None

async def gen_all():
    json_files = sorted(POSTS_DIR.glob("*.json"))
    cutoff = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=48)
    fresh = []
    for jf in json_files:
        try:
            with open(jf) as f:
                _art = json.load(f)
        except Exception:
            continue
        d = _parse_date(_art.get("date"))
        if d is not None and d >= cutoff:
            fresh.append(jf)
    print(f"Gen TTS for {len(fresh)} new articles (last 48h, cutoff={cutoff.isoformat()}); skipped {len(json_files)-len(fresh)} older", flush=True)
    only = {s.strip() for s in os.environ.get("SLUGS", "").split(",") if s.strip()}
    if only:
        fresh = [jf for jf in fresh if jf.stem in only]
        print(f"SLUGS filter active: {len(fresh)} matched of {len(only)} requested", flush=True)
    json_files = fresh
    print(f"Gen TTS for {len(json_files)} articles...", flush=True)
    gen_ok = gen_skip = gen_fail = 0
    for i, jf in enumerate(json_files):
        with open(jf) as f:
            article = json.load(f)
        slug = article.get("slug")
        if not slug:
            continue
        out_path = os.path.join(TMP_DIR, f"{slug}.mp3")
        if os.path.exists(out_path) and os.path.getsize(out_path) > 500:
            gen_skip += 1
            continue
        title = article.get("title", "")
        body_html = article.get("bodyHtml", "")
        if body_html:
            text = re.sub(r"<[^>]+>", " ", strip_nonprose(body_html))
            for a, b in [("&amp;", "&"), ("&lt;", "<"), ("&gt;", ">"),
                         ("&quot;", '"'), ("&#39;", "'"), ("&nbsp;", " ")]:
                text = text.replace(a, b)
            text = re.sub(r"\s+", " ", text).strip()
            text = f"{title}. {text}"
        else:
            text = f"{title}. {article.get('summary', '')}"
        if len(text) < 50:
            continue
        for attempt in (1, 2):
            try:
                await asyncio.wait_for(
                    generate_one(slug, text, out_path), timeout=GEN_TIMEOUT
                )
                gen_ok += 1
                break
            except Exception as e:
                if os.path.exists(out_path):
                    os.unlink(out_path)
                if attempt == 2:
                    gen_fail += 1
                    print(f"  Fail {slug}: {type(e).__name__} {e}", flush=True)
                else:
                    print(f"  Retry {slug}: {type(e).__name__}", flush=True)
                    await asyncio.sleep(3)
        if (i + 1) % 30 == 0:
            print(f"  ... {gen_ok} ok, {gen_fail} fail ({i+1}/{len(json_files)})", flush=True)
        await asyncio.sleep(0.1)
    print(f"  OK={gen_ok} Skip={gen_skip} Fail={gen_fail}", flush=True)
    return list(Path(TMP_DIR).glob("*.mp3"))

def upload_all(mp3_files):
    total = len(mp3_files)
    print(f"Upload {total} files to R2...", flush=True)
    token = os.environ.get("CLOUDFLARE_API_TOKEN", "")
    acct = os.environ.get("CLOUDFLARE_ACCOUNT_ID", "")
    if not token or not acct:
        print("  CLOUDFLARE_API_TOKEN or CLOUDFLARE_ACCOUNT_ID not set", flush=True)
        return
    ok = fail = 0
    bucket = "the-signal-audio"
    for i, filepath in enumerate(mp3_files):
        slug = filepath.stem
        key = f"v2/{slug}.mp3"
        try:
            data = filepath.read_bytes()
            url = f"https://api.cloudflare.com/client/v4/accounts/{acct}/r2/buckets/{bucket}/objects/{key}"
            req = urllib.request.Request(url, data=data, method="PUT")
            req.add_header("Authorization", f"Bearer {token}")
            req.add_header("Content-Type", "audio/mpeg")
            resp = urllib.request.urlopen(req, timeout=45)
            if resp.status == 200:
                ok += 1
                filepath.unlink()
            else:
                fail += 1
                print(f"  Upload fail {slug}: HTTP {resp.status}", flush=True)
        except urllib.error.HTTPError as e:
            fail += 1
            print(f"  HTTP {e.code} {slug}", flush=True)
        except Exception as e:
            fail += 1
            print(f"  Upload err {slug}: {e}", flush=True)
        if (i + 1) % 25 == 0:
            print(f"  {ok}/{i+1} uploaded", flush=True)
        time.sleep(0.5)
    print(f"  Uploaded={ok} Failed={fail}", flush=True)
    for f in Path(TMP_DIR).glob("*.mp3"):
        f.unlink()
    print("Cleaned up", flush=True)

if __name__ == "__main__":
    mp3s = asyncio.run(gen_all())
    if mp3s:
        upload_all(mp3s)
    else:
        print("No MP3s to upload", flush=True)
