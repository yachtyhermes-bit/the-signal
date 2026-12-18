#!/usr/bin/env python3
"""Generate FULL-LENGTH Andrew TTS for one article slug (no 5000-char cap),
then verify and upload to R2 v2/<slug>.mp3.

Chunks the narration text into <=2400-char sentence groups, synthesises each with
the edge-tts CLI (isolated subprocess, retries), concatenates the MP3 frames, and
only uploads after duration/size checks pass. Verify-then-delete on upload.

Usage:
    python3 scripts/tts-chunk-upload.py <slug> [--dry-run] [--keep]

Text extraction goes through scripts/tts_text.py so the "Numbers That Matter"
stats card is never narrated.
"""
import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from tts_text import article_to_tts_text  # noqa: E402

VOICE = "en-US-AndrewNeural"
BUCKET = "the-signal-audio"
CHUNK_CHARS = 2400
ATTEMPTS = 5


def load_env():
    if os.environ.get("CLOUDFLARE_API_TOKEN") and os.environ.get("CLOUDFLARE_ACCOUNT_ID"):
        return
    dv = ROOT / ".dev.vars"
    if dv.exists():
        for line in dv.read_text().splitlines():
            if "=" in line and not line.strip().startswith("#"):
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def split_text(text, limit=CHUNK_CHARS):
    """Split on sentence boundaries into parts no longer than `limit` chars."""
    sentences = re.split(r"(?<=[.!?])\s+", text)
    parts, cur = [], ""
    for s in sentences:
        while len(s) > limit:  # pathological single sentence: hard split on commas/space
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
        out = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "csv=p=0", str(path)],
            capture_output=True, text=True, timeout=60).stdout.strip()
        return float(out) if out else 0.0
    except Exception:
        return 0.0


def synth(part_text, out_mp3, workdir):
    """edge-tts CLI synthesis with retries; returns (ok, size, note)."""
    txt = Path(workdir) / (Path(out_mp3).stem + ".txt")
    txt.write_text(part_text, encoding="utf-8")
    last_size, last_note = 0, ""
    for attempt in range(1, ATTEMPTS + 1):
        try:
            r = subprocess.run(
                [sys.executable, "-m", "edge_tts", "--voice", VOICE,
                 "--file", str(txt), "--write-media", str(out_mp3)],
                capture_output=True, text=True, timeout=360)
            size = os.path.getsize(out_mp3) if os.path.exists(out_mp3) else 0
            bpc = size / max(1, len(part_text))
            if size > 1000 and 300 <= bpc <= 620:
                return True, size, f"{bpc:.1f} b/char"
            note = f"attempt {attempt}: {size} B ({bpc:.1f} b/char) rc={r.returncode}"
            if size and size == last_size and size > 1000:
                # deterministic repeat = complete render, even if bpc looks odd
                return True, size, f"{bpc:.1f} b/char (stable repeat)"
            last_size, last_note = size, note
        except subprocess.TimeoutExpired:
            last_note = f"attempt {attempt}: CLI timeout"
            last_size = os.path.getsize(out_mp3) if os.path.exists(out_mp3) else 0
        except Exception as e:  # noqa: BLE001
            last_note = f"attempt {attempt}: {e}"
        if os.path.exists(out_mp3):
            os.unlink(out_mp3)
    return False, 0, last_note


def upload(path, key):
    token = os.environ["CLOUDFLARE_API_TOKEN"]
    acct = os.environ["CLOUDFLARE_ACCOUNT_ID"]
    data = Path(path).read_bytes()
    url = f"https://api.cloudflare.com/client/v4/accounts/{acct}/r2/buckets/{BUCKET}/objects/{key}"
    req = urllib.request.Request(url, data=data, method="PUT")
    req.add_header("Authorization", f"Bearer {token}")
    req.add_header("Content-Type", "audio/mpeg")
    with urllib.request.urlopen(req, timeout=90) as resp:
        if resp.status != 200:
            return False, f"PUT HTTP {resp.status}"
    vreq = urllib.request.Request(url, method="GET")
    vreq.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(vreq, timeout=90) as resp:
        got = len(resp.read())
    if got != len(data):
        return False, f"GET size mismatch {got} != {len(data)}"
    return True, f"PUT+GET {got} B exact"


def main():
    argv = sys.argv[1:]
    max_chars = None
    if "--max-chars" in argv:
        i = argv.index("--max-chars")
        max_chars = int(argv[i + 1])
        argv = argv[:i] + argv[i + 2:]
    args = [a for a in argv if not a.startswith("--")]
    flags = {a for a in argv if a.startswith("--")}
    if not args:
        print("usage: tts-chunk-upload.py <slug> [--dry-run] [--keep] [--max-chars N]")
        return 2
    slug = args[0]
    load_env()
    art = json.loads((ROOT / "articles" / "posts" / f"{slug}.json").read_text())
    text = article_to_tts_text(art)
    if max_chars and len(text) > max_chars:
        cut = text.rfind(". ", 0, max_chars)
        text = text[: cut + 1] if cut > max_chars * 0.6 else text[:max_chars]
        print(f"capped narration at {len(text)} chars (--max-chars {max_chars})", flush=True)
    parts = split_text(text)
    print(f"slug={slug} chars={len(text)} chunks={len(parts)} "
          f"sizes={[len(p) for p in parts]}", flush=True)

    workdir = tempfile.mkdtemp(prefix=f"tts-{slug[:18]}-")
    mp3s = []
    for i, part in enumerate(parts):
        out = os.path.join(workdir, f"p{i}.mp3")
        ok, size, note = synth(part, out, workdir)
        print(f"  chunk {i+1}/{len(parts)} ({len(part)} chars): "
              f"{'OK' if ok else 'FAIL'} {size} B {note}", flush=True)
        if not ok:
            print(f"GAVE UP on chunk {i+1}; nothing uploaded", flush=True)
            return 1
        mp3s.append(out)

    full = os.path.join(workdir, "full.mp3")
    with open(full, "wb") as f:
        for m in mp3s:
            f.write(Path(m).read_bytes())
    size = os.path.getsize(full)
    dur = duration_of(full)
    cps = len(text) / dur if dur else 0
    print(f"assembled {size} B / {size/len(text):.1f} b/char / {dur:.2f} s "
          f"({cps:.1f} chars/sec)", flush=True)
    if not (280 <= size / len(text) <= 500 and 11 <= cps <= 19):
        print("REJECT: assembled file outside completeness bands; not uploading", flush=True)
        return 1

    if "--dry-run" in flags:
        print(f"dry-run: kept {workdir}/full.mp3", flush=True)
        return 0

    ok, note = upload(full, f"v2/{slug}.mp3")
    print(f"upload {'OK' if ok else 'FAIL'}: {note}", flush=True)
    if ok and "--keep" not in flags:
        for f in Path(workdir).glob("*"):
            f.unlink()
        os.rmdir(workdir)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
