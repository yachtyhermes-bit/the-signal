#!/usr/bin/env python3
"""Resume-capable chunked edge-tts CLI synth + verify-upload for The Signal.

Why this exists: the project's scripts/tts-chunk-upload.py uses mkdtemp per run, so on a
flaky edge-tts night (fast 0 B fails interleaved with successes) every re-run re-synths
chunks that already succeeded. This script caches parts in /tmp/signal-tts/.part-<slug>-NNN.mp3,
so a re-run only pays for the chunks still missing. See SKILL.md pitfall 13j.

Usage:
    cd /home/chino/thesignal
    .venv/bin/python3 -u <this script> <slug> [slug2 ...] [--cap=<slug>:<chars>]

Cap convention: pass `--cap=<slug>:5000` for long-form etf-review-*/focus-list-* slugs.
"""
import json
import os
import re
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path("/home/chino/thesignal")
TMP = Path("/tmp/signal-tts")
VOICE = "en-US-AndrewNeural"
BUCKET = "the-signal-audio"
CHUNK = 900
ATTEMPTS = 6
BPC_LO, BPC_HI = 300.0, 620.0

sys.path.insert(0, str(ROOT / "scripts"))
from tts_text import article_to_tts_text  # noqa: E402


def load_env():
    for line in (ROOT / ".dev.vars").read_text().splitlines():
        line = line.strip()
        if "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def split_text(text, limit=CHUNK):
    sents = re.split(r"(?<=[.!?])\s+", text)
    parts, cur = [], ""
    for s in sents:
        while len(s) > limit:
            cut = s.rfind(" ", 0, limit)
            cut = cut if cut > limit // 2 else limit
            if cur:
                parts.append(cur)
                cur = ""
            parts.append(s[:cut].strip())
            s = s[cut:].strip()
        if len(cur) + len(s) + 1 <= limit:
            cur = (cur + " " + s).strip()
        else:
            if cur:
                parts.append(cur)
            cur = s
    if cur:
        parts.append(cur)
    return [p for p in parts if p.strip()]


def duration_of(path):
    try:
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                              "-of", "csv=p=0", str(path)],
                             capture_output=True, text=True, timeout=60).stdout.strip()
        return float(out) if out else 0.0
    except Exception:
        return 0.0


def synth_part(text, out_mp3, txt):
    txt.write_text(text, encoding="utf-8")
    last = 0
    for att in range(1, ATTEMPTS + 1):
        t0 = time.time()
        try:
            subprocess.run([sys.executable, "-m", "edge_tts", "--voice", VOICE,
                            "--file", str(txt), "--write-media", str(out_mp3)],
                           capture_output=True, text=True, timeout=300)
        except subprocess.TimeoutExpired:
            pass
        size = out_mp3.stat().st_size if out_mp3.exists() else 0
        bpc = size / max(1, len(text))
        if size > 1000 and BPC_LO <= bpc <= BPC_HI:
            print(f"  att{att} OK {size}B ({bpc:.0f} b/c) {time.time()-t0:.0f}s", flush=True)
            return True
        if size > 1000 and size == last:
            print(f"  att{att} OK {size}B ({bpc:.0f} b/c stable repeat)", flush=True)
            return True
        print(f"  att{att} bad {size}B ({bpc:.0f} b/c) {time.time()-t0:.0f}s", flush=True)
        last = size
        if out_mp3.exists():
            out_mp3.unlink()
        time.sleep(15 + 5 * att)
    return False


def upload(path, key):
    token = os.environ["CLOUDFLARE_API_TOKEN"]
    acct = os.environ["CLOUDFLARE_ACCOUNT_ID"]
    data = Path(path).read_bytes()
    url = f"https://api.cloudflare.com/client/v4/accounts/{acct}/r2/buckets/{BUCKET}/objects/{key}"
    req = urllib.request.Request(url, data=data, method="PUT")
    req.add_header("Authorization", f"Bearer {token}")
    req.add_header("Content-Type", "audio/mpeg")
    with urllib.request.urlopen(req, timeout=120) as resp:
        if resp.status != 200:
            return False, f"PUT HTTP {resp.status}"
    vreq = urllib.request.Request(url, method="GET")
    vreq.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(vreq, timeout=120) as resp:
        got = len(resp.read())
    if got != len(data):
        return False, f"GET size mismatch {got} != {len(data)}"
    return True, f"PUT+GET {got} B exact"


def gen(slug, cap=None):
    art = json.loads((ROOT / "articles/posts" / f"{slug}.json").read_text())
    text = article_to_tts_text(art)
    if cap and len(text) > cap:
        cut = text.rfind(". ", 0, cap)
        text = text[:cut + 1] if cut > cap * 0.6 else text[:cap]
    chunks = split_text(text)
    print(f"== {slug}: {len(text)} chars -> {len(chunks)} chunks", flush=True)
    TMP.mkdir(exist_ok=True)
    parts = []
    for i, ch in enumerate(chunks):
        p = TMP / f".part-{slug}-{i:03d}.mp3"
        parts.append(p)
        if p.exists() and p.stat().st_size > 1000:
            bpc = p.stat().st_size / max(1, len(ch))
            if BPC_LO <= bpc <= BPC_HI:
                print(f"  chunk {i}/{len(chunks)} cached {p.stat().st_size}B", flush=True)
                continue
            p.unlink()
        print(f"  chunk {i}/{len(chunks)} ({len(ch)} chars)", flush=True)
        if not synth_part(ch, p, TMP / f".part-{slug}-{i:03d}.txt"):
            print(f"  GAVE UP chunk {i} — re-run keeps cached parts", flush=True)
            return False
    out = TMP / f"{slug}.mp3"
    with open(out, "wb") as fh:
        for p in parts:
            fh.write(p.read_bytes())
    sz = out.stat().st_size
    dur = duration_of(out)
    cps = len(text) / dur if dur else 0
    print(f"== assembled {sz}B / {sz/len(text):.1f} b/char / {dur:.1f}s ({cps:.1f} chars/sec)", flush=True)
    if dur and cps < 9.5:
        print("  WARN short duration — possible truncation", flush=True)
    ok, note = upload(out, f"v2/{slug}.mp3")
    print(f"== upload {'OK' if ok else 'FAIL'}: {note}", flush=True)
    if ok:
        for p in parts:
            p.unlink(missing_ok=True)
        for p in TMP.glob(f".part-{slug}-*.txt"):
            p.unlink(missing_ok=True)
        out.unlink(missing_ok=True)
    return ok


def main():
    load_env()
    caps = {}
    args = []
    for a in sys.argv[1:]:
        if a.startswith("--cap="):
            s, c = a[6:].split(":")
            caps[s] = int(c)
        else:
            args.append(a)
    ok = True
    for slug in args:
        ok = gen(slug, caps.get(slug)) and ok
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
