#!/usr/bin/env python3
"""Hero for rklb-neutron-backlog-launch-duopoly-2026 (fal flux/schnell).

Subject: a slender two-stage orbital rocket standing on a coastal launch pad
at dawn, cryogenic frost venting from the tanks, ocean and low hills behind,
hazy golden light, low angle long-lens framing. Must read unmistakably as a
commercial launch site. NO company logo/name anywhere.

Rules:
- PHOTO-REALISTIC editorial stock photograph ONLY.
- TEXT-FREE: no letters, numbers, logos, brand names, signage, watermarks.
- No illustration, digital art, neon, glowing lines, synthwave, geometric
  patterns, data centers, server rooms.
- Generate 1440x810, finalize 1536x864, hard cap 500KB.
- Hard cap: at most 3 FAL generations (ATTEMPT 1..3).

Usage: ATTEMPT=1 /home/chino/video-venv/bin/python3 \
  scripts/gen-rklb-neutron-hero-20261109.py
"""
import os
import sys
import requests
from PIL import Image

SLUG = os.environ.get("SLUG", "rklb-neutron-backlog-launch-duopoly-2026")
ATTEMPT = os.environ.get("ATTEMPT", "1")
OUTPUT = f"/home/chino/thesignal/public/img/articles/{SLUG}.jpg"
BACKUP = f"/home/chino/thesignal/_backup_dist/img/articles/{SLUG}.jpg"
W, H = 1440, 810
FINAL_W, FINAL_H = 1536, 864
MAX_BYTES = 500 * 1024

NO_TEXT = (
    "The image contains absolutely no readable text anywhere: no letters, no "
    "words, no numbers, no digits, no legible printed characters, no company "
    "logo, no brand name, no wordmark, no painted lettering on the rocket or "
    "the pad, no signage, no placards, no banners, no stickers with writing, "
    "no serial labels, no watermark, no caption, no signature. Every surface "
    "of the rocket body and every piece of ground equipment in the frame is "
    "plain, smooth and unmarked. No illustration, no digital art, no cartoon, "
    "no 3D render, no CGI, no neon, no glowing lines, no synthwave, no "
    "holograms, no HUD overlays, no geometric light patterns, no abstract "
    "data visualisation, no data center, no server room, no server racks."
)

PROMPTS = {
    # 1 — primary: low-angle long lens, rocket on coastal pad at dawn
    "1": (
        "Photo-realistic professional editorial stock photograph, landscape "
        "orientation, of a real commercial orbital launch site at dawn. A "
        "slender two-stage orbital rocket stands vertically, filling the "
        "centre of the frame from near the ground to just below the top "
        "edge: a tall smooth white cylindrical first stage with a gently "
        "tapered ogive nose, matte off-white paint with soft weathering and "
        "a faint seam line running its length, a slightly narrower upper "
        "stage above it, and small black composite landing legs folded flat "
        "against the base. Thin white cryogenic vapour vents and curls away "
        "from the mid-body and the base of the tanks, drifting sideways in "
        "the morning air, soft and diffuse, catching the low sun. The rocket "
        "stands on a concrete launch mount beside a low steel service tower "
        "and a short grey access arm, simple industrial ground equipment, "
        "all plain and unmarked. Shot from a low angle on the ground looking "
        "up, with a long telephoto lens at 300mm: the rocket looms, "
        "compressed perspective, the horizon low in frame behind it. Behind "
        "the pad the Pacific ocean stretches flat and pewter-grey to a hazy "
        "horizon, with low dark coastal hills running along the left side. "
        "The sky is a soft gradient of pale peach and warm gold near the "
        "horizon rising to dusty blue overhead, thin haze over everything, "
        "the sun just above the water off-frame right throwing long warm "
        "light across the concrete and rim-lighting the rocket's right edge "
        "while its left side stays cool shadow. Muted natural palette of "
        "off-white, warm sand gold, sea grey and soft blue. Real optical "
        "character: slight atmospheric compression, fine natural sensor "
        "grain, gentle lens vignette, honest contrast, calm and "
        "unretouched, no glossy CGI sheen. 16:9 landscape composition. "
        + NO_TEXT
    ),
    # 2 — wider: pad, tower and ocean in frame, rocket right of centre
    "2": (
        "Documentary photograph of a working coastal spaceport in the first "
        "light of morning, landscape orientation, available light only. In "
        "the right third of the frame a slender two-stage orbital launch "
        "vehicle stands upright on its concrete pad: a smooth white "
        "cylindrical booster about sixty metres tall, clean matte white "
        "with subtle vertical streaking, a slim upper stage and a rounded "
        "payload fairing at the top, no markings of any kind on its skin. "
        "Wisps of white oxygen vapour bleed from a vent near the upper "
        "tank and trail off to the left, thin and soft in the still air. "
        "To its left stands a plain grey steel service tower of open "
        "lattice girders, a horizontal access arm reaching toward the "
        "rocket, and a scatter of low concrete structures and a fuel tank "
        "at ground level, all weathered industrial grey concrete and "
        "galvanised steel, blank and unlettered. The photograph is taken "
        "from a low vantage point on a dirt access road, looking slightly "
        "up, with a long lens so the pad structures stack up against the "
        "sky. Beyond the pad the ground falls away to a wide calm ocean, "
        "pale silver-grey, meeting a hazy horizon, and low rolling coastal "
        "hills sit dark along the left distance, soft with morning mist. "
        "The dawn sky is warm: a band of apricot and pale gold low on the "
        "horizon fading up into a washed lavender-blue, thin high cloud "
        "catching pink light. The low sun is off-frame to the right, "
        "raking warm golden light across the concrete apron and lighting "
        "the rocket's white skin with a soft warm glow on one side and "
        "cool blue shadow on the other. Natural muted colour, sea haze, "
        "fine grain, slight vignette, a real photograph with honest "
        "imperfections, no CGI, no retouching. 16:9 landscape composition. "
        + NO_TEXT
    ),
    # 3 — tighter hero: rocket dominant, frost plume, dawn ocean bokeh
    "3": (
        "Professional stock photograph, landscape orientation, a commercial "
        "orbital rocket on its coastal launch pad at sunrise, framed tight "
        "and shot from low down with a long telephoto lens. The rocket "
        "dominates the centre-left of the frame, rising from the bottom "
        "edge almost to the top: a tall slender two-stage vehicle in clean "
        "matte white, its cylindrical body smooth and unmarked, a subtle "
        "horizontal seam where the stages join, a smooth conical fairing at "
        "the nose, and dark folded landing legs and engine housing at the "
        "base above a concrete mount. Cold white vapour pours steadily from "
        "the tank vents, a soft billowing plume drifting down and to the "
        "right, backlit by the low sun so its edges glow warm while its "
        "body stays cool grey. Part of a plain steel service structure and "
        "a concrete blockhouse sit out of focus at the right edge, soft "
        "grey shapes, completely blank and unlettered, reading clearly as "
        "launch-site infrastructure. The background dissolves in long-lens "
        "compression into a hazy golden dawn: the flat calm ocean behind "
        "the pad catching a wide band of pale gold light, a low dark ridge "
        "of coastal hills along the left horizon, mist hanging in the "
        "middle distance, and a soft sky graded from warm amber at the "
        "horizon to a pale dusty blue above. The sun is just off the right "
        "edge of frame, low and diffused by haze, casting warm rim light "
        "along the right side of the rocket body, deep soft shadow on the "
        "left, and a gentle golden haze over the whole scene. Restrained "
        "natural palette of warm gold, off-white, sea grey and blue. "
        "Authentic photographic texture: shallow depth of field with the "
        "rocket sharp and the ocean behind softly blurred, fine sensor "
        "grain, slight lens vignette, atmospheric haze, no glossy CGI "
        "sheen, calm and documentary. 16:9 landscape composition. "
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
                    if key:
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


def crop_to_ratio(img):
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


def save_under_cap(img, path):
    for q in (92, 90, 88, 86, 84, 82, 80, 78, 76, 74):
        img.save(path, "JPEG", quality=q, optimize=True, progressive=True)
        size = os.path.getsize(path)
        print(f"  q={q} -> {size} bytes")
        if size < MAX_BYTES:
            return size
    return os.path.getsize(path)


def main():
    if ATTEMPT not in PROMPTS:
        print(f"ERROR: no prompt for ATTEMPT={ATTEMPT}")
        sys.exit(1)
    prompt = PROMPTS[ATTEMPT]
    print(f"SLUG={SLUG} ATTEMPT={ATTEMPT}")
    img = generate(prompt, OUTPUT)
    img = crop_to_ratio(img)
    size = save_under_cap(img, OUTPUT)
    print(f"Saved final hero: {OUTPUT}  dimensions={img.size}  bytes={size}")
    os.makedirs(os.path.dirname(BACKUP), exist_ok=True)
    img.save(BACKUP, "JPEG", quality=90, optimize=True, progressive=True)
    print(f"Mirrored to {BACKUP}  bytes={os.path.getsize(BACKUP)}")


if __name__ == "__main__":
    main()
