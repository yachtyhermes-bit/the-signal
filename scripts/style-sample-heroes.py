#!/usr/bin/env python3
"""Generate three 'animated' hero style samples for the SoFi bank-charter article."""
import os
import sys

import requests
from PIL import Image

OUT = '/tmp/style_samples'
SUBJECT = ("a small neighbourhood bank branch on a quiet American main street at dusk, "
           "warm light in the windows, a customer walking in with a phone in hand, "
           "no readable text anywhere, no logos, no signage lettering")

STYLES = {
    'a-3d-film': ("3D animated feature film still, Pixar and DreamWorks look, expressive "
                  "stylized characters with soft rounded shapes, cinematic global "
                  "illumination, warm bounce light, shallow depth of field, high detail "
                  "materials, 16:9 widescreen frame"),
    'b-2d-illustration': ("modern editorial 2D illustration, bold clean shapes, confident "
                          "line work, flat colour blocks with subtle grain texture, limited "
                          "warm palette, stylised proportions, magazine feature artwork, "
                          "16:9 widescreen frame"),
    'c-3d-diorama': ("stylised 3D isometric diorama, miniature cutaway scene on a rounded "
                     "base, glossy clay-like materials, soft studio lighting, tilt-shift "
                     "focus, motion-graphics explainer look, 16:9 widescreen frame"),
}


def load_key():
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
    import fal_client
    key = load_key()
    if not key:
        sys.exit('no FAL_KEY')
    os.environ['FAL_KEY'] = key
    os.makedirs(OUT, exist_ok=True)
    for name, style in STYLES.items():
        prompt = f"{style}. Subject: {SUBJECT}. The image is completely free of lettering: no text, no words, no numbers, no signs with writing, no brand marks."
        res = fal_client.subscribe('fal-ai/flux/schnell', arguments={
            'prompt': prompt,
            'image_size': {'width': 1024, 'height': 576},
            'num_inference_steps': 4,
            'enable_safety_checker': False,
        })
        url = res['images'][0]['url']
        path = f'{OUT}/{name}.jpg'
        open(path, 'wb').write(requests.get(url, timeout=120).content)
        img = Image.open(path)
        print(name, img.size, os.path.getsize(path), path)


if __name__ == '__main__':
    main()
