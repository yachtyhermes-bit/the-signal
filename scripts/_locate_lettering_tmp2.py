#!/usr/bin/env python3
"""Ask Gemini for the pixel bounding box of any lettering in an image."""
import base64
import sys

import requests
from PIL import Image, ImageDraw

IMG = sys.argv[1]
KEY = open('/home/chino/video_output/.gemini_key').read().strip().split('\n')[0].strip()
URL = ('https://generativelanguage.googleapis.com/v1beta/models/'
       'gemini-2.5-flash:generateContent')

im = Image.open(IMG).convert('RGB')
w, h = im.size

# draw a light grid with cell labels so the model can reference cells
grid = im.copy()
d = ImageDraw.Draw(grid)
CX, CY = 8, 5
for i in range(1, CX):
    x = w * i // CX
    d.line([(x, 0), (x, h)], fill=(255, 0, 255), width=2)
for j in range(1, CY):
    y = h * j // CY
    d.line([(0, y), (w, y)], fill=(255, 0, 255), width=2)
grid_path = '/tmp/_grid.png'
grid.save(grid_path)

PROMPT = f"""This image is {w}x{h} pixels, overlaid with a {CX}x{CY} magenta grid (columns A-H left to right, rows 1-5 top to bottom).

Find any LETTERING on the artwork itself (ignore the magenta grid lines and letters I drew). I mean: labels, plates, stencils, signs, screens, captions, numbers, pseudo-script or scribbled marks that imitate writing.

For each instance report:
- which grid cell (e.g. "D2")
- approximate bounding box in pixels as (x0, y0, x1, y1)
- rough size in pixels
- what it looks like (readable word? garbled pseudo-script? plain scribble?)

If there is none, say NONE. Keep it to a short list."""

b64 = base64.b64encode(open(grid_path, 'rb').read()).decode()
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
    print(resp.json()['candidates'][0]['content']['parts'][0]['text'].strip())
except Exception:  # noqa: BLE001
    print('PARSE FAIL:', resp.text[:400])
