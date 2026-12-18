#!/usr/bin/env python3
"""The Signal house hero: hand-inked technical illustration with watercolour wash.

Matches the SPCX / Starmind orbital-compute hero: fine-liner ink linework,
hairline mechanical detail, cross-hatched shadow, flat opaque watercolour in a
restrained palette, bare paper highlights, wide editorial composition.

Usage:
  SUBJECT="a neighbourhood bank branch in cutaway ..." \
  /home/chino/video-venv/bin/python3 scripts/gen-hero-ink.py <slug>
"""
import os
import sys

import requests
from PIL import Image

W, H = 1536, 864
FINAL_W, FINAL_H = 1920, 1080
MAX_BYTES = 400 * 1024

STYLE = (
    "Hand-inked editorial illustration in fine-liner pen and watercolour wash, "
    "technical-illustration precision, highly detailed and densely worked: {subject}. Crisp black ink outlines with "
    "a heavier contour on the main silhouette and hairline lines for panels, "
    "rivets, seams and mechanical detail drawn with a ruler; strict parallel "
    "and cross-hatched ink lines for shadow and volume, never soft pencil "
    "shading. Layered watercolour washes build volume, shadow and atmosphere over "
    "flat opaque colour in a restrained palette of concrete "
    "grey, warm cream paper, burnt orange, dusty cerulean blue and charcoal; "
    "smooth airbrushed wash only for atmospheric glow; large areas of bare white "
    "paper left as highlights; slight warm paper grain. Wide 16:9 editorial "
    "paper grain. Full-bleed 16:9 editorial composition filling the entire frame edge to edge with one clear focal object and generous breathing space around it; the background is fully painted in a flat charcoal or deep slate wash, never blank white paper. "
    "No photorealism, no 3D render, no CGI, no neon, no glowing UI, no lens "
    "flare, no digital-art sheen, no gradient fills on objects."
)

NO_TEXT = (
    " Absolutely no lettering anywhere: no text, no letters, no words, no "
    "numbers, no signage with writing, no brand names, no logos, no trademarks, "
    "no watermark, no credit line, no caption, no artist signature or scrawl in "
    "any corner, no drawn frame, no white margin, no border. Every "
    "sign, screen, label and document is a blank unmarked surface."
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
        sys.exit('usage: gen-hero-ink.py <slug>   (SUBJECT env var required)')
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
    if os.environ.get('DRY_RUN') == '1':
        print(prompt)
        return
    print('generating ink hero…')
    res = fal_client.subscribe('fal-ai/flux/schnell', arguments={
        'prompt': prompt,
        'image_size': {'width': W, 'height': H},
        'num_inference_steps': 4,
        'enable_safety_checker': False,
    })
    url = res['images'][0]['url']
    raw_path = f'/tmp/{slug}-ink.jpg'
    open(raw_path, 'wb').write(requests.get(url, timeout=180).content)

    img = Image.open(raw_path).convert('RGB')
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
