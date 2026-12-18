#!/usr/bin/env python3
"""Hero for cyber-platform-consolidation-economics-explainer-2026 (fal flux/schnell).

Subject: enterprise security teams and the business of consolidating security
tools — a real security operations center at dusk with analysts at work in front
of a wall of monitoring screens. Human, workplace, moody real office light.

Rules:
- Photo-realistic editorial photograph ONLY. No illustration, digital art, neon,
  synthwave, glowing lines, geometric patterns, abstract art, 3D render.
- TEXT-FREE: no readable characters, no letters, no numbers, no logos, no brand
  marks, no UI labels. Screens show only blurred abstract shapes.
- NO data center: no server-room hallway, no server racks, no aisle of boxes.
- Generate 1440x810, finalize 1920x1080.

Usage: ATTEMPT=1 /home/chino/video-venv/bin/python3 \
    scripts/gen-cyber-platform-consolidation-economics-explainer-hero.py
"""
import os
import shutil
import sys

import requests
from PIL import Image

SLUG = os.environ.get("SLUG", "cyber-platform-consolidation-economics-explainer-2026")
ATTEMPT = os.environ.get("ATTEMPT", "1")
OUTPUT = f"/home/chino/thesignal/public/img/articles/{SLUG}.jpg"
BACKUP = f"/home/chino/thesignal/_backup_dist/img/articles/{SLUG}.jpg"
W, H = 1440, 810
FINAL_W, FINAL_H = 1920, 1080

CLEAN = (
    "Photo-realistic professional editorial stock photograph, shot on a full-frame camera, "
    "natural available light, shallow depth of field, realistic skin, fabric and glass texture, "
    "subtle film grain, honest muted colour. Absolutely no text anywhere in the frame: no "
    "letters, no numbers, no words, no signage, no labels, no logos, no brand marks, no "
    "watermarks, no captions, no readable user interface text — every screen shows only soft "
    "blurred abstract shapes and out-of-focus colour. No illustration, no digital art, no "
    "cartoon, no 3D render, no CGI, no painting, no neon, no synthwave, no glowing lines, no "
    "light trails, no geometric patterns, no circuit-board motifs, no HUD overlays, no "
    "holograms, no floating charts. Not a data center, no server room, no server racks, no "
    "aisle of equipment. Not a boardroom: no conference table, no meeting-room layout, nobody "
    "in a suit, no presentation screen at the head of a table."
)

SUBJECT_1 = (
    "A modern security operations centre at dusk. Two analysts sit at long curved desks in the "
    "middle distance, seen from behind and slightly to the side so their faces are turned away; "
    "one leans toward a laptop, the other half-lit in profile. Above and behind them a wide wall "
    "of large monitoring screens glows with soft, heavily blurred abstract blue and amber shapes "
    "— indistinct fields of colour with no readable content. A glass partition to the right "
    "carries faint reflections of the screens and the room's warm small desk lamps. Cool ambient "
    "light from the screens mixes with warm pools of lamplight on the desks; empty coffee cups, "
    "a notebook and a headset lie on the desk nearest camera, softly out of focus. Shot on a "
    "35mm lens at f/2 from eye level, the room's mid-ground sharp, the foreground desk edge and "
    "the far corner dissolving into blur. 16:9 landscape composition."
)

SUBJECT_2 = (
    "A quiet corporate security operations centre in the evening, photographed across a desk "
    "island at shoulder height. In the foreground, out of focus, the dark silhouette of a "
    "monitor's edge and a pair of headphones; beyond it an analyst in a plain dark sweater sits "
    "at a desk facing a bank of four screens, back to camera, head turned slightly away, one "
    "hand resting on a keyboard. Two colleagues stand talking in the blurred background near a "
    "glass wall, bodies soft and features indistinct. The screens show only diffuse, unreadable "
    "glows of teal, blue and warm orange. Overhead office lighting is dimmed; a warm task lamp "
    "on the analyst's desk throws a small pool of golden light. Shot on an 85mm lens at f/1.8, "
    "very shallow depth of field, the analyst sharp against a softly bokeh'd room, gentle "
    "vignette. 16:9 landscape composition."
)

SUBJECT_3 = (
    "An editorial photograph of a security analyst's workstation in a dim open-plan operations "
    "room at night, framing the person three-quarter from the side. The analyst, in a plain "
    "shirt with sleeves rolled up, sits hunched at a desk keyboard, face lit softly from below "
    "by a monitor and turned away from camera, expression not readable. Three monitors stand on "
    "the desk, their surfaces filled with vague blurred colour — cool blue panels, a wash of "
    "amber — nothing legible. Behind the desk a taller wall display is turned to soft bokeh, "
    "and a colleague walks past in the far background as a dark blur. The room is mostly in "
    "shadow with cool screen light and one warm overhead fixture above the next desk; a white "
    "mug, a phone and a stack of paper sit on the desk. Shot on a 50mm lens at f/2 from a "
    "slightly high angle, honest grain, natural falloff into shadow. 16:9 landscape composition."
)

PROMPTS = {
    "1": "Professional editorial stock photograph of " + SUBJECT_1 + " " + CLEAN,
    "2": "Professional editorial stock photograph of " + SUBJECT_2 + " " + CLEAN,
    "3": "Professional editorial stock photograph of " + SUBJECT_3 + " " + CLEAN,
}


def load_fal_key():
    env_path = "/home/chino/hermes-workspace/studio-api/.env"
    if os.path.exists(env_path):
        with open(env_path) as f:
            for line in f:
                if line.startswith("FAL_KEY="):
                    key = line.split("=", 1)[1].strip().strip('"').strip("'")
                    os.environ["FAL_KEY"] = key
                    return key
    real_path = "/home/chino/video_output/.fal_real"
    if os.path.exists(real_path):
        with open(real_path) as f:
            raw = f.read().strip().split("\n")[0]
            key = raw.split("|", 1)[1] if "|" in raw else raw
            if key:
                os.environ["FAL_KEY"] = key
                return key
    return os.environ.get("FAL_KEY")


def generate(prompt, out_path):
    import fal_client
    key = load_fal_key()
    if not key:
        print("ERROR: FAL_KEY not found")
        sys.exit(1)
    print("Generating image with fal flux/schnell...")
    result = fal_client.subscribe(
        "fal-ai/flux/schnell",
        arguments={
            "prompt": prompt,
            "image_size": {"width": W, "height": H},
            "num_inference_steps": 4,
            "enable_safety_checker": False,
        },
    )
    image_url = None
    if "images" in result and len(result["images"]) > 0:
        image_url = result["images"][0]["url"]
    elif "output" in result:
        image_url = result["output"]
    elif "image" in result:
        image_url = result["image"]
    if not image_url:
        print(f"ERROR: Could not find image URL in result: {result}")
        sys.exit(1)
    print(f"Image URL: {image_url}")
    r = requests.get(image_url, timeout=120)
    r.raise_for_status()
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "wb") as f:
        f.write(r.content)
    img = Image.open(out_path)
    print(f"Downloaded: {out_path}  size={img.size}  bytes={len(r.content)}")
    return img


def crop_to_16x9(img):
    w, h = img.size
    target_ratio = FINAL_W / FINAL_H
    cur_ratio = w / h
    if cur_ratio > target_ratio:
        new_w = int(h * target_ratio)
        left = (w - new_w) // 2
        img = img.crop((left, 0, left + new_w, h))
    elif cur_ratio < target_ratio:
        new_h = int(w / target_ratio)
        top = (h - new_h) // 2
        img = img.crop((0, top, w, top + new_h))
    return img.resize((FINAL_W, FINAL_H), Image.LANCZOS)


def main():
    if ATTEMPT not in PROMPTS:
        print(f"ERROR: no prompt for ATTEMPT={ATTEMPT}")
        sys.exit(1)
    print(f"SLUG={SLUG} ATTEMPT={ATTEMPT}")
    print("PROMPT: " + PROMPTS[ATTEMPT])
    img = generate(PROMPTS[ATTEMPT], OUTPUT)
    img = crop_to_16x9(img).convert("RGB")
    quality = 92
    img.save(OUTPUT, "JPEG", quality=quality, optimize=True)
    size = os.path.getsize(OUTPUT)
    # Keep under 400KB while preserving detail.
    while size >= 400 * 1024 and quality > 70:
        quality -= 4
        img.save(OUTPUT, "JPEG", quality=quality, optimize=True)
        size = os.path.getsize(OUTPUT)
    print(f"Saved final hero: {OUTPUT}  dimensions={img.size}  bytes={size}  q={quality}")
    os.makedirs(os.path.dirname(BACKUP), exist_ok=True)
    shutil.copyfile(OUTPUT, BACKUP)
    print(f"Mirrored to {BACKUP}")


if __name__ == "__main__":
    main()
