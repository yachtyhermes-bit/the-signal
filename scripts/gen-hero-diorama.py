#!/usr/bin/env python3
"""Hero generator — Signal house style: isometric 3D diorama (clay/miniature).

One look for every article hero: a miniature scene on a rounded plinth, glossy
clay-like materials, soft studio light, tilt-shift depth of field, warm palette,
absolutely no lettering anywhere.

Usage:
  SUBJECT="a small corner bank branch ..." \
  /home/chino/video-venv/bin/python3 scripts/gen-hero-diorama.py <slug>
"""
import os
import sys

import requests
from PIL import Image

W, H = 1440, 810
FINAL_W, FINAL_H = 1920, 1080
MAX_BYTES = 400 * 1024

STYLE = (
    "Stylised 3D isometric diorama of {subject}, presented as a miniature "
    "cutaway model on a rounded charcoal-grey stone display plinth with a thin "
    "brass rim and a matte edge. Glossy clay-like materials, "
    "soft matte surfaces, gentle bevels and rounded corners, tiny stylised "
    "figures with simple rounded limbs and no fine finger detail. Soft studio "
    "lighting from the upper left, warm key light and cool fill, gentle contact "
    "shadows on the plinth, tilt-shift shallow depth of field with a blurred "
    "background, premium motion-graphics explainer look, warm saturated palette "
    "with cream, terracotta and deep teal accents, 16:9 widescreen composition, "
    "generous negative space at the top of the frame."
)

NO_TEXT = (
    " There is no sign board, no fascia, no nameplate and no lettering anywhere: "
    "no text, no letters, no words, no numbers, no signage with writing, no brand "
    "names, no logos, no trademarks, no watermarks, no credit line, no caption, no "
    "border. Any architectural space where a sign would normally sit is a blank "
    "smooth unmarked surface. The entire model is completely free of lettering: absolutely no text, no "
    "letters, no words, no numbers, no signage with writing, no brand names, no "
    "logos, no trademarks, no watermarks. Every sign, plaque, screen, label and "
    "document is a blank smooth surface with no marks at all. No photorealistic "
    "human skin, no uncanny realism, no photograph, no stock-photo look, no "
    "neon, no sci-fi HUD, no floating UI, no holograms."
)


def load_fal_key():
    for p in ('/home/chino/hermes-workspace/studio-api/.env',
              '/home/chino/.hermes/profiles/yachty/.env'):
        if not os.path.exists(p):
            continue
        for line in open(p, errors='ignore'):
            if line.strip().startswith('FAL_KEY='):
                k = line.split('=', 1)[1].strip().strip('"').strip("'")
                if k:
                    return k
    real = '/home/chino/video_output/.fal_real'
    if os.path.exists(real):
        raw = open(real).read().strip().split('\n')[0]
        return raw.split('|', 1)[1] if '|' in raw else raw
    return os.environ.get('FAL_KEY')


def main():
    if len(sys.argv) < 2:
        sys.exit('usage: gen-hero-diorama.py <slug>  (SUBJECT env var required)')
    slug = sys.argv[1]
    subject = os.environ.get('SUBJECT', '').strip()
    if not subject:
        sys.exit('SUBJECT env var required')

    key = load_fal_key()
    if not key:
        sys.exit('ERROR: FAL_KEY not found')
    os.environ['FAL_KEY'] = key

    import fal_client

    prompt = STYLE.format(subject=subject) + NO_TEXT
    print('generating diorama hero…')
    res = fal_client.subscribe('fal-ai/flux/schnell', arguments={
        'prompt': prompt,
        'image_size': {'width': W, 'height': H},
        'num_inference_steps': 4,
        'enable_safety_checker': False,
    })
    url = res['images'][0]['url']
    raw_path = f'/tmp/{slug}-diorama.jpg'
    open(raw_path, 'wb').write(requests.get(url, timeout=180).content)

    img = Image.open(raw_path).convert('RGB')
    # center-crop to 16:9 then upscale to 1920x1080
    cw, ch = img.size
    target = FINAL_W / FINAL_H
    if cw / ch > target:
        nw = int(ch * target)
        img = img.crop(((cw - nw) // 2, 0, (cw + nw) // 2, ch))
    else:
        nh = int(cw / target)
        img = img.crop((0, (ch - nh) // 2, cw, (ch + nh) // 2))
    img = img.resize((FINAL_W, FINAL_H), Image.Resampling.LANCZOS)

    out = f'/home/chino/thesignal/public/img/articles/{slug}.jpg'
    backup = f'/home/chino/thesignal/_backup_dist/img/articles/{slug}.jpg'
    quality = 90
    while True:
        img.save(out, 'JPEG', quality=quality, optimize=True, progressive=True)
        size = os.path.getsize(out)
        if size <= MAX_BYTES or quality <= 72:
            break
        quality -= 4
    os.makedirs(os.path.dirname(backup), exist_ok=True)
    img.save(backup, 'JPEG', quality=quality, optimize=True, progressive=True)
    print(f'wrote {out} ({size // 1024} KB, q{quality}) and backup')


if __name__ == '__main__':
    main()
