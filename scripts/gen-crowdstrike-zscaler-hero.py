#!/usr/bin/env python3
"""Hero for crowdstrike-zscaler-all-stock-cyber-consolidation-2026 (fal flux/schnell).

Subject: a landmark acquisition — two executives shaking hands across a
boardroom table, city skyline at dusk through floor-to-ceiling windows.
Photo-realistic editorial stock photography only.

Usage: ATTEMPT=1 /home/chino/video-venv/bin/python3 \
    scripts/gen-crowdstrike-zscaler-hero.py
"""
import os
import shutil
import sys

import requests
from PIL import Image

SLUG = os.environ.get("SLUG", "crowdstrike-zscaler-all-stock-cyber-consolidation-2026")
ATTEMPT = os.environ.get("ATTEMPT", "1")
OUTPUT = f"/home/chino/thesignal/public/img/articles/{SLUG}.jpg"
BACKUP = f"/home/chino/thesignal/_backup_dist/img/articles/{SLUG}.jpg"
W, H = 1440, 810
FINAL_W, FINAL_H = 1536, 864

CLEAN = (
    "Photo-realistic professional editorial stock photograph, shot on a full-frame camera with an "
    "85mm lens, natural available light mixed with warm interior lighting, shallow depth of field, "
    "realistic skin texture, accurate wool suit fabric and polished wood and glass surfaces, subtle "
    "film grain, honest muted corporate colour grade. Absolutely no text anywhere in the frame: no "
    "letters, no numbers, no words, no signage, no labels, no logos, no brand marks, no watermarks, "
    "no captions, no charts, no graphs, no documents with readable writing, no screens displaying "
    "data. No illustration, no digital art, no cartoon, no 3D render, no CGI, no painting, no neon, "
    "no synthwave, no glowing lines, no light trails, no geometric patterns, no circuit-board motifs, "
    "no HUD overlays, no holograms, no floating charts. Not a data center, no server room, no server "
    "racks, no aisle of equipment. 16:9 landscape composition."
)

SUBJECT_1 = (
    "A wide editorial photograph inside a modern corporate boardroom at dusk. Two business executives "
    "in dark tailored suits stand at the far side of a long polished conference table, leaning in to "
    "shake hands, their clasped hands at the centre of the frame. Both are seen in three-quarter view, "
    "faces calm and professional, soft focus. Behind them floor-to-ceiling windows run the length of "
    "the room, showing a city skyline at dusk — blue-grey towers, warm scattered window lights and a "
    "deep amber horizon. A glass partition wall on the left reflects the skyline faintly. The tabletop "
    "is empty and mirror-polished, catching long soft reflections of the window light. Shot from eye "
    "level across the table, the two figures sharp and the foreground chair backs softly out of focus."
)

SUBJECT_2 = (
    "A corporate boardroom photographed at shoulder height, framing two executives in suits shaking "
    "hands over a polished dark wood conference table. The nearer executive is seen from behind and "
    "slightly to the side, shoulders in soft focus in the foreground; the other faces camera in "
    "three-quarter profile, expression composed. Their hands meet in a firm clasp in the middle of the "
    "frame. Tall glass walls and floor-to-ceiling windows wrap the room behind them, with a dusk city "
    "skyline — layered towers, cooling blue haze, pinpricks of window light — softly blurred beyond the "
    "glass. Warm recessed ceiling lights pool on the table; a single leather chair sits out of focus at "
    "the edge of frame. Very shallow depth of field, gentle vignette."
)

SUBJECT_3 = (
    "An editorial stock photograph of an executive handshake concluding a deal, taken from a low "
    "three-quarter angle in a glass-walled boardroom. Two people in well-cut suits — one taller, one "
    "slightly turned — grip hands firmly across the end of a long conference table, forearms and cuffs "
    "crisply lit, hands cleanly rendered. Behind them a wall of floor-to-ceiling windows shows a city "
    "skyline at dusk under a fading orange and slate-blue sky; interior glass panels mirror the towers "
    "in soft double reflections. The table surface is glossy and bare; a slim leather folio lies closed "
    "and unreadable at the far corner. Professional corporate lighting, cool daylight from the windows "
    "against warm ceiling fixtures, natural shadow falloff, subtle grain."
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
