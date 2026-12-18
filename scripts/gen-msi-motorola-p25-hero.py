#!/usr/bin/env python3
"""Regenerate hero for msi-motorola-solutions-p25-network-moat-2026 (fal flux/schnell).

Subject: Motorola Solutions' public-safety radio network business — a hilltop
land-mobile radio site at dusk: steel lattice tower carrying sector antennas
and microwave dishes above a concrete equipment shelter, city lights on the
horizon. Ink and watercolour illustration, no writing of any kind.

HARD CAP: 2 fal flux/schnell generations total (ATTEMPT 1-2).

Usage: ATTEMPT=1 /home/chino/video-venv/bin/python3 \
    scripts/gen-msi-motorola-p25-hero.py
"""
import os
import shutil
import sys
import requests
from PIL import Image

SLUG = os.environ.get("SLUG", "msi-motorola-solutions-p25-network-moat-2026")
ATTEMPT = os.environ.get("ATTEMPT", "1")
OUTPUT = f"/home/chino/thesignal/public/img/articles/{SLUG}.jpg"
BACKUP = f"/home/chino/thesignal/_backup_dist/img/articles/{SLUG}.jpg"
W, H = 1440, 810
FINAL_W, FINAL_H = 1536, 864

NO_TEXT = (
    "The artwork contains absolutely no writing: no text, no letters, no "
    "numbers, no words, no signage, no labels, no plates or plaques, no "
    "badges, no brand names, no logos, no manufacturer marks, no watermark, "
    "no signature, no artist's mark, no scribbles, no pseudo-script, no "
    "captions, no overlay. No computer screens, no monitors, no phone "
    "screens, no charts, no graphs. No red carpet, no people in suits, no "
    "figures, no humans in the frame."
)

PROMPTS = {
    "1": (
        "Hand-drawn ink and watercolour illustration, 16:9 landscape, loose "
        "confident pen linework with transparent watercolour washes on warm "
        "cream paper, visible paper grain, muted indigo, ochre, slate grey and "
        "burnt orange palette. A remote hilltop radio communications site at "
        "dusk, seen from a few metres away at ground level. A tall steel "
        "lattice tower stands just right of centre, guyed and bolted, "
        "carrying three grey panel sector antennas near the top and two pale "
        "microwave dish antennas lower down on outrigger arms; thin cable "
        "trays run down the legs. At its base, a squat windowless concrete "
        "equipment shelter with a flat roof, a steel door and a small "
        "ventilation louvre, plus a pad-mounted cabinet and a propane "
        "cylinder. Coarse dry hillside grass and gravel in the foreground, a "
        "chain-link fence line receding to the left. Beyond the ridge the land "
        "falls away into layered blue-grey hills, with a scatter of warm "
        "yellow city lights glowing in the valley haze under a deep dusk sky "
        "fading from slate blue to apricot at the horizon. Calm documentary "
        "mood, honest hand-made texture. " + NO_TEXT
    ),
    "2": (
        "Ink and watercolour illustration in an editorial reportage style, "
        "16:9 landscape, fine black pen outlines, flat transparent washes, "
        "soft bleed at the edges, off-white textured paper, restrained palette "
        "of prussian blue, olive, warm grey and dusty orange. Wide view of a "
        "public-safety radio site on a bare hilltop at blue hour: a slim open "
        "steel lattice mast at the left third of the frame, its head crowded "
        "with tall narrow panel antennas and a drum-shaped microwave dish, "
        "coax cables taped down the tower legs. Next to it a plain concrete "
        "hut with an antenna-entry panel and air-conditioning grille, a low "
        "gravel pad, a fence with a gate, a single post-mounted lamp. Rolling "
        "scrubland in the middle distance, then a wide valley of fields and a "
        "distant town rendered as a wash of tiny warm lights in evening mist. "
        "Sky left mostly empty for text, gradating from deep indigo at the top "
        "to pale gold low down. Quiet, factual, unglamorous infrastructure. "
        + NO_TEXT
    ),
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
    model = os.environ.get("MODEL", "fal-ai/flux/schnell")
    print(f"Generating image with {model}...")
    steps = int(os.environ.get("STEPS", "4" if "schnell" in model else "28"))
    args = {
        "prompt": prompt,
        "image_size": {"width": W, "height": H},
        "num_inference_steps": steps,
        "enable_safety_checker": False,
    }
    if "schnell" not in model:
        args["guidance_scale"] = float(os.environ.get("GUIDANCE", "3.0"))
    seed = os.environ.get("SEED")
    if seed:
        args["seed"] = int(seed)
        print(f"  seed={seed}")
    result = fal_client.subscribe(model, arguments=args)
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
        print(f"ERROR: no prompt for ATTEMPT={ATTEMPT} (hard cap: 1-2)")
        sys.exit(1)
    prompt = PROMPTS[ATTEMPT]
    print(f"SLUG={SLUG} ATTEMPT={ATTEMPT}")
    img = generate(prompt, OUTPUT).convert("RGB")
    img = crop_to_16x9(img)
    quality = 92
    img.save(OUTPUT, "JPEG", quality=quality, optimize=True)
    size = os.path.getsize(OUTPUT)
    while size > 390000 and quality > 55:
        quality -= 4
        img.save(OUTPUT, "JPEG", quality=quality, optimize=True)
        size = os.path.getsize(OUTPUT)
    print(f"Saved final hero: {OUTPUT}  dimensions={img.size}  bytes={size}  q={quality}")
    os.makedirs(os.path.dirname(BACKUP), exist_ok=True)
    shutil.copy(OUTPUT, BACKUP)
    print(f"Mirrored to {BACKUP}")


if __name__ == "__main__":
    main()
