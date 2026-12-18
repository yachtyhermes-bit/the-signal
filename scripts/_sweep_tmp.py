#!/usr/bin/env python3
"""Sweep a region in overlapping sub-crops; ask neutrally about writing-like marks."""
import base64
import sys

import requests
from PIL import Image

KEY = open('/home/chino/video_output/.gemini_key').read().strip().split('\n')[0].strip()
URL = ('https://generativelanguage.googleapis.com/v1beta/models/'
       'gemini-2.5-flash:generateContent')

IMG = sys.argv[1]
X0, Y0, X1, Y1 = (int(v) for v in sys.argv[2:6])
NX, NY = 3, 2
ZOOM = 8

PROMPT = """Magnified crop from a hand-inked watercolour illustration. Ignore composition and style. Answer three short lines:
1) OBJECTS: name the objects you see.
2) WRITING: transcribe any letters/numbers character by character if genuinely identifiable; if the marks only resemble writing (hatching, scratches, scuffs, panel seams), say "NONE - marks are not writing".
3) PLATE: if there is a rectangular plate, panel or sign, say whether its face is blank or carries marks."""

im = Image.open(IMG).convert('RGB')
tw = (X1 - X0) // NX
th = (Y1 - Y0) // NY
ov = 30

for j in range(NY):
    for i in range(NX):
        a = max(0, X0 + i * tw - ov)
        b = max(0, Y0 + j * th - ov)
        c = min(im.width, X0 + (i + 1) * tw + ov)
        d = min(im.height, Y0 + (j + 1) * th + ov)
        crop = im.crop((a, b, c, d))
        crop = crop.resize((crop.width * ZOOM, crop.height * ZOOM), Image.LANCZOS)
        p = '/tmp/_sweep.png'
        crop.save(p)
        b64 = base64.b64encode(open(p, 'rb').read()).decode()
        r = requests.post(URL, headers={'x-goog-api-key': KEY, 'Content-Type': 'application/json'},
                          json={'contents': [{'parts': [
                              {'text': PROMPT},
                              {'inline_data': {'mime_type': 'image/png', 'data': b64}}]}]},
                          timeout=120)
        try:
            t = r.json()['candidates'][0]['content']['parts'][0]['text'].strip()
        except Exception:  # noqa: BLE001
            t = 'PARSE FAIL ' + r.text[:150]
        print(f'--- ({a},{b})-({c},{d}) ---')
        print(t)
