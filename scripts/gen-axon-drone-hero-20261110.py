#!/usr/bin/env python3
"""Generate hero for axon-ai-era-plan-federal-drone-gap-2026 (fal flux/schnell).

Subject: Axon Enterprise (AXON) — public-safety technology: police body
cameras, connected evidence software, counter-drone (drone detection) for
federal agencies.

Scene chosen: ROOFTOP COUNTER-DRONE DETECTION AT DUSK — a compact detection
unit on a tripod on a city rooftop, a small quadcopter hovering above, hazy
skyline, distant police light bar blurred below. Deliberately NOT a data
centre / server room. Attempt 3 is the fallback (body camera close-up).

HARD CAP: 3 fal flux/schnell generations total (ATTEMPT 1-3). Never a 4th.

Usage: ATTEMPT=1 /home/chino/video-venv/bin/python3 \
    scripts/gen-axon-drone-hero-20261110.py
"""
import os
import shutil
import sys
import requests
from PIL import Image

SLUG = os.environ.get("SLUG", "axon-ai-era-plan-federal-drone-gap-2026")
ATTEMPT = os.environ.get("ATTEMPT", "1")
OUTPUT = f"/home/chino/thesignal/public/img/articles/{SLUG}.jpg"
BACKUP = f"/home/chino/thesignal/_backup_dist/img/articles/{SLUG}.jpg"
W, H = 1440, 810
FINAL_W, FINAL_H = 1920, 1080

NO_TEXT = (
    "The scene contains no writing at all: no text, no letters, no numbers, "
    "no words, no signage, no labels, no stickers, no badges with lettering, "
    "no screen showing characters, no brand names, no manufacturer logos, no "
    "watermark, no captions. No illustration, no digital art, no cartoon, no "
    "3D render, no CGI, no neon, no synthwave, no glowing geometric lines, no "
    "light trails, no futuristic HUD graphics, no augmented-reality overlays, "
    "no abstract digital patterns, no charts or graphs. Not a data centre, no "
    "server room, no server racks, no server aisle."
)

PROMPTS = {
    "1": (
        "Professional stock photograph, realistic photo, shot on 50mm at "
        "f/2.8, 16:9 landscape. Dusk on the flat gravel roof of a mid-rise "
        "city building. In the left third, a compact counter-drone detection "
        "unit stands on a black aluminium tripod: a small white and grey "
        "cylindrical radar-and-antenna housing about the size of a coffee "
        "canister, with a thin vertical antenna rod, a short cable running "
        "down the tripod leg to a rugged black case resting on the roof. The "
        "unit is razor sharp, matte plastic and brushed metal catching the "
        "last cool light, with honest wear and a little dust. Above and to "
        "the right, twenty metres out over the roof edge, a small grey "
        "quadcopter drone hovers in mid-air, four thin rotor arms and a "
        "compact body silhouetted against the pale sky, blades slightly "
        "blurred with motion, soft and slightly out of focus. Behind it, a "
        "hazy city skyline of plain office towers fades into blue-grey "
        "evening haze, rooftop air-conditioning units and water tanks low in "
        "the frame, and far below in the street canyon a single distant "
        "police light bar smears red and blue bokeh through the haze. "
        "Overcast cinematic light, soft flat sky, natural colour, calm and "
        "quiet mood, nothing menacing. Shallow depth of field with real "
        "optical bokeh, sensor noise, fine film grain, subtle vignette, "
        "slightly off-centre framing. No people looking at camera. " + NO_TEXT
    ),
    "2": (
        "Professional stock photograph, realistic photo, shot on 85mm at "
        "f/2.0, 16:9 landscape. A rooftop at blue hour viewed from a low "
        "angle: in the sharp foreground right, a compact grey counter-drone "
        "detection antenna unit — a squat cylindrical radome roughly thirty "
        "centimetres across, mounted on a slim black tripod, with a short "
        "whip antenna and a coiled cable — sits on a concrete parapet beside "
        "a galvanised steel roof rail. The white painted parapet is "
        "weathered and stained, and a scattering of gravel and a cigarette "
        "butt lie on the concrete. Beyond the rail the frame opens onto a "
        "wide, softly blurred city at dusk: pale grey tower silhouettes in "
        "layers of haze, a few windows lit warm yellow, distant streetlights "
        "as small round bokeh. High in the upper left of the sky, a small "
        "quadcopter drone hovers in flight, out of focus, a dark cross shape "
        "against pale peach and grey cloud. Overcast even light, cool "
        "blue-grey tone with a faint warm horizon, natural colour, calm "
        "documentary mood. Very shallow depth of field, tactile concrete and "
        "painted metal texture, real lens blur, sensor noise, fine grain, "
        "subtle vignette. No text anywhere. " + NO_TEXT
    ),
    "3": (
        "Professional stock photograph, realistic photo, shot on 50mm at "
        "f/2.0, 16:9 landscape. Close-up inside a patrol car in soft natural "
        "daylight from the side window: the chest rig of a police officer in "
        "a plain dark navy uniform shirt, and clipped to the centre of the "
        "rig a modern black body camera — a small rounded rectangular "
        "polycarbonate housing about ten centimetres tall with a recessed "
        "glass lens, a ring of tiny status LED pinholes, a sturdy metal "
        "mounting clip and a short braided cable disappearing under the "
        "shirt. The camera body is in razor-sharp focus, its matte black "
        "surface showing fine scuffs and a little dust; the officer's chest "
        "and shoulder fall softly out of focus behind it, face not visible "
        "in frame. The car interior — dark grey door trim, a hint of a "
        "partition grille — is a smooth dark bokeh background, with soft "
        "overcast window light raking across the lens glass. Natural colour, "
        "shallow depth of field, real optical blur, sensor noise, fine grain, "
        "subtle vignette, calm documentary mood. No text anywhere. " + NO_TEXT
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
    print("Generating image with fal flux/schnell...")
    args = {
        "prompt": prompt,
        "image_size": {"width": W, "height": H},
        "num_inference_steps": 4,
        "enable_safety_checker": False,
    }
    seed = os.environ.get("SEED")
    if seed:
        args["seed"] = int(seed)
        print(f"  seed={seed}")
    result = fal_client.subscribe("fal-ai/flux/schnell", arguments=args)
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
        print(f"ERROR: no prompt for ATTEMPT={ATTEMPT} (hard cap: 1-3)")
        sys.exit(1)
    prompt = PROMPTS[ATTEMPT]
    print(f"SLUG={SLUG} ATTEMPT={ATTEMPT}")
    img = generate(prompt, OUTPUT)
    img = crop_to_16x9(img)
    quality = 92
    img.save(OUTPUT, "JPEG", quality=quality, optimize=True)
    size = os.path.getsize(OUTPUT)
    while size > 390000 and quality > 60:
        quality -= 4
        img.save(OUTPUT, "JPEG", quality=quality, optimize=True)
        size = os.path.getsize(OUTPUT)
    print(f"Saved final hero: {OUTPUT}  dimensions={img.size}  bytes={size}  q={quality}")
    os.makedirs(os.path.dirname(BACKUP), exist_ok=True)
    shutil.copy(OUTPUT, BACKUP)
    print(f"Mirrored to {BACKUP}")


if __name__ == "__main__":
    main()
