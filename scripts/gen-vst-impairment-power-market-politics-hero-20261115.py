#!/usr/bin/env python3
"""Generate hero for vst-impairment-power-market-politics-2026 (fal flux/schnell).

Subject: Vistra Corp (VST) — a Texas competitive power producer — and how the
AI-power trade ran into politics: an impairment charge, a state election result,
and PJM capacity-market fights over who pays for data-center load. The image is
a real, documentary-style photograph of a large natural-gas power plant with
cooling towers and high-voltage transmission lines at dusk in flat Texas
scrubland. Industrial, sun-bleached, no people's faces.

Rules:
- Photo-realistic professional stock photograph ONLY. No illustration, digital
  art, neon, synthwave, glowing lines, geometric patterns, abstract art.
- TEXT-FREE: no readable characters, no brand names, no logos, no signage.
- NO data center / server aisle / rack composition.
- Generate 1440x810, finalize 1920x1080 center-crop.

Usage: ATTEMPT=1 /home/chino/video-venv/bin/python3 \
    scripts/gen-vst-impairment-power-market-politics-hero-20261115.py
"""
import os
import sys
import requests
from PIL import Image

SLUG = os.environ.get("SLUG", "vst-impairment-power-market-politics-2026")
ATTEMPT = os.environ.get("ATTEMPT", "1")
OUTPUT = f"/home/chino/thesignal/public/img/articles/{SLUG}.jpg"
BACKUP = f"/home/chino/thesignal/_backup_dist/img/articles/{SLUG}.jpg"
W, H = 1440, 810
FINAL_W, FINAL_H = 1920, 1080

CLEAN = (
    "Photo-realistic professional stock photograph. Realistic photo, shallow depth of field, "
    "professional lighting. Completely clean and unmarked: no text, no letters, no numbers, no "
    "words, no signage, no labels, no brand names, no logos, no company marks, no watermark, no "
    "signature, no caption, no readable screens. No illustration, no digital art, no cartoon, no "
    "3D render, no CGI, no painting, no neon, no synthwave, no glowing lines, no light trails, no "
    "geometric patterns, no abstract shapes, no HUD overlays, no holograms, no charts or graphs, "
    "no futuristic sci-fi architecture. Not a data center, no server aisle, no server racks, no "
    "cable runs, no office interior, no cleanroom, no people in the foreground."
)

SUBJECT_1 = (
    "a large natural-gas fired power plant seen from a low rise in flat, sun-bleached Texas "
    "scrubland at dusk. Two big concrete cooling towers vent thin white steam into a pale "
    "apricot and slate-blue sky, the low sun behind them throwing a soft warm rim along their "
    "curves. To the right, a lattice of steel high-voltage transmission towers carries heavy "
    "cables away across the plain, receding into hazy distance. The plant itself is a long "
    "industrial block of grey clad buildings, stacks and pipework, weathered and slightly dusty, "
    "small sodium work lights just coming on as warm pinpoints. Foreground is dry yellow mesquite "
    "grass and cracked caliche dirt, softly out of focus. Atmospheric dust haze, natural "
    "wide-angle compression warmth. Shot on a 35mm lens at f/4 from eye level, the towers and "
    "transmission lines crisp, foreground grass melting into soft blur, gentle shadow detail, "
    "natural sensor noise, slight film grain, subtle vignette, honest concrete, rusted steel and "
    "dust texture. 16:9 landscape composition."
)

SUBJECT_2 = (
    "a ground-level documentary photograph beside a Texas natural-gas power plant at sunset: on "
    "the left, the base of a vast weathered concrete cooling tower with pale mineral streaking, "
    "its curved wall filling the left third and running out of the top of frame, thin steam "
    "drifting from it. On the right, a tall steel lattice transmission tower with thick cables "
    "sweeping off toward a second pylon far away. Between them a sun-bleached service road, dusty "
    "pipework, a transformer yard with plain grey equipment, and dry scrub. The sky is deep "
    "amber near the horizon fading to dusty blue overhead, the sun low and half-hazed behind "
    "dust. Late golden light rakes across the concrete and steel. Shot on a 50mm lens at f/2.8, "
    "tack sharp on the tower wall and latticed steel, service road and weeds falling into soft "
    "blur, natural sensor noise, slight film grain, subtle vignette, realistic weathered concrete, "
    "rusted metal and sun-dried grass texture. 16:9 landscape composition."
)

SUBJECT_3 = (
    "a wide photograph of a natural-gas power station complex in flat Texas prairie just after "
    "sunset, blue hour. A long run of low grey industrial buildings, exhaust stacks and a pair of "
    "cooling towers sit against a sky of dusty rose at the horizon grading to cool slate blue. "
    "Rows of high-voltage transmission lines and steel pylons cross the whole frame left to right, "
    "receding in perspective, cables sagging in long catenaries. A few warm amber work lights glow "
    "at the plant, no other lights, nothing neon. Dry pale grass, a wire fence and a dirt track "
    "fill the foreground, all softly defocused. Dust haze softens the far pylons. Shot on a 70mm "
    "lens at f/4 from a slight rise, the nearest pylon and plant detail crisp, foreground grass "
    "smoothly blurred, deep clean shadow, natural sensor noise, slight film grain, subtle vignette, "
    "authentic industrial and prairie texture. 16:9 landscape composition."
)

PROMPTS = {
    "1": "Professional stock photograph of " + SUBJECT_1 + " " + CLEAN,
    "2": "Professional stock photograph of " + SUBJECT_2 + " " + CLEAN,
    "3": "Professional stock photograph of " + SUBJECT_3 + " " + CLEAN,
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
    img.save(OUTPUT, "JPEG", quality=92, optimize=True)
    size = os.path.getsize(OUTPUT)
    print(f"Saved final hero: {OUTPUT}  dimensions={img.size}  bytes={size}")
    if size < 51200:
        img.save(OUTPUT, "JPEG", quality=98, optimize=True)
        print(f"Re-saved with higher quality: {os.path.getsize(OUTPUT)} bytes")
    os.makedirs(os.path.dirname(BACKUP), exist_ok=True)
    img.save(BACKUP, "JPEG", quality=92, optimize=True)
    print(f"Mirrored to {BACKUP}")


if __name__ == "__main__":
    main()
