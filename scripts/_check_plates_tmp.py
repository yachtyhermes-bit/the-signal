#!/usr/bin/env python3
"""For each candidate plate box, ask Gemini whether it contains lettering."""
import base64
import subprocess
import sys

import requests
from PIL import Image

IMG = sys.argv[1]
KEY = open('/home/chino/video_output/.gemini_key').read().strip().split('\n')[0].strip()
URL = ('https://generativelanguage.googleapis.com/v1beta/models/'
       'gemini-2.5-flash:generateContent')

# candidate boxes from _find_plate_tmp.py output: x0,y0,w,h
BOXES = [
    (551, 107, 241, 69), (396, 400, 91, 56), (477, 517, 130, 83),
    (300, 60, 180, 48), (1074, 60, 126, 41), (1020, 60, 180, 57),
    (820, 92, 114, 90), (856, 171, 72, 27), (550, 410, 35, 32),
    (550, 352, 66, 16), (674, 190, 166, 39), (996, 145, 36, 29),
    (616, 145, 98, 22), (831, 176, 21, 19),
]

PROMPT = ("Look only at this small crop of an illustration. Is there any LETTERING here — "
          "readable words, pseudo-script, or marks that imitate writing on a plate, label or panel? "
          "Reply in two short lines: LETTERING: YES/NO then WHAT: <quote or description>.")

out = []
for (x, y, w, h) in BOXES:
    pad = 10
    box = (max(0, x - pad), max(0, y - pad),
           min(Image.open(IMG).width, x + w + pad), min(Image.open(IMG).height, y + h + pad))
    c = Image.open(IMG).crop(box)
    c = c.resize((c.width * 5, c.height * 5), Image.LANCZOS)
    p = '/tmp/_plate.png'
    c.save(p)
    b64 = base64.b64encode(open(p, 'rb').read()).decode()
    r = requests.post(URL, headers={'x-goog-api-key': KEY, 'Content-Type': 'application/json'},
                      json={'contents': [{'parts': [
                          {'text': PROMPT},
                          {'inline_data': {'mime_type': 'image/png', 'data': b64}}]}]},
                      timeout=120)
    try:
        t = r.json()['candidates'][0]['content']['parts'][0]['text'].strip()
    except Exception:  # noqa: BLE001
        t = 'PARSE FAIL'
    print(f'box {box} -> {t}')
    out.append((box, t))

print('\n--- flagged ---')
for box, t in out:
    if 'LETTERING: YES' in t:
        print(box, '|', t.replace('\n', ' / '))
