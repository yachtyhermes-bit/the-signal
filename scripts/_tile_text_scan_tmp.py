#!/usr/bin/env python3
"""Tile-scan a hero image for legible/garbled text, signatures and margins."""
import base64
import sys

import requests
from PIL import Image

IMG = sys.argv[1]
COLS = int(sys.argv[2]) if len(sys.argv) > 2 else 3
ROWS = int(sys.argv[3]) if len(sys.argv) > 3 else 2

KEY = open('/home/chino/video_output/.gemini_key').read().strip().split('\n')[0].strip()
URL = ('https://generativelanguage.googleapis.com/v1beta/models/'
       'gemini-2.5-flash:generateContent')

PROMPT = """This is one crop of a larger illustration. Ignore style and subject. Do only this:
1) TEXT: Is there any LETTERING in this crop at all? Report every instance: fully readable words (quote them) vs garbled letter-soup / pseudo-script / scribbled marks that do not read as words. State NONE if there is no lettering whatsoever.
2) SIGNATURE: Is there a handwritten signature, scrawl, artist mark or watermark (often a cursive squiggle in a corner, sometimes with a copyright symbol)? State NONE if not.
3) MARGIN: Is any edge of this crop plain unpainted white paper forming a border? State NONE if not.
Answer in three short labelled lines only."""

im = Image.open(IMG).convert('RGB')
w, h = im.size
tw, th = w // COLS, h // ROWS
overlap = 24

for r in range(ROWS):
    for c in range(COLS):
        x0 = max(0, c * tw - overlap)
        y0 = max(0, r * th - overlap)
        x1 = min(w, (c + 1) * tw + overlap)
        y1 = min(h, (r + 1) * th + overlap)
        crop = im.crop((x0, y0, x1, y1))
        crop = crop.resize((crop.width * 2, crop.height * 2), Image.LANCZOS)
        path = f'/tmp/_tile_{r}{c}.png'
        crop.save(path)
        b64 = base64.b64encode(open(path, 'rb').read()).decode()
        resp = requests.post(
            URL,
            headers={'x-goog-api-key': KEY, 'Content-Type': 'application/json'},
            json={'contents': [{'parts': [
                {'text': PROMPT},
                {'inline_data': {'mime_type': 'image/png', 'data': b64}},
            ]}]},
            timeout=180,
        )
        try:
            out = resp.json()['candidates'][0]['content']['parts'][0]['text'].strip()
        except Exception:  # noqa: BLE001
            out = 'PARSE FAIL: ' + resp.text[:200]
        print(f'--- tile r{r}c{c} (x{x0}-{x1} y{y0}-{y1}) ---')
        print(out)
