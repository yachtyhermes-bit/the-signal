#!/usr/bin/env python3
"""Generate hero for cat-anthropic-generator-queue-2026 (fal flux/schnell).

Subject: Caterpillar (CAT) supplying gas generator sets / turbines to power
AI data centers.

Scene chosen: HEAVY GAS-GENERATOR MANUFACTURING & SHIPPING, not a data center.

  ATTEMPT 1 — heavy-engine assembly hall: a huge V-configuration industrial gas
  reciprocating engine (generator set) on a steel assembly stand.
  ATTEMPT 2 — factory shipping yard: rows of containerised generator sets /
  gas turbine packages on steel skids under a crane.
  ATTEMPT 3 — close detail of an industrial gas turbine's machined casing and
  bolted flange on a workshop bench.

Deliberately NOT a data-center hallway / server aisle / server room. No digital
art, neon, synthwave, glowing lines, geometric abstraction, text, logos.

HARD CAP: 3 fal flux/schnell generations total (ATTEMPT 1-3). Never a 4th.

Usage: ATTEMPT=1 /home/chino/video-venv/bin/python3 \
    scripts/gen-cat-generator-hero-20261109.py
"""
import os
import shutil
import sys
import requests
from PIL import Image

SLUG = os.environ.get("SLUG", "cat-anthropic-generator-queue-2026")
ATTEMPT = os.environ.get("ATTEMPT", "1")
OUTPUT = f"/home/chino/thesignal/public/img/articles/{SLUG}.jpg"
BACKUP = f"/home/chino/thesignal/_backup_dist/img/articles/{SLUG}.jpg"
W, H = 1440, 810
FINAL_W, FINAL_H = 1920, 1080

NO_TEXT = (
    "The scene is completely free of any writing: no text, no letters, no "
    "numbers, no words, no signage, no labels, no stickers, no barcodes, no "
    "part numbers, no printed markings, no silkscreen text, no nameplates, "
    "no data plates, no hazard decals, no yellow warning stickers, no "
    "pictogram symbols or icons on any machine, no manufacturer's plate, no "
    "cable tags, no wire markers, no zip-tie tags, "
    "display showing characters, no brand names, no logos, no watermark, "
    "no captions, no legible writing of any kind anywhere. No illustration, "
    "no digital art, no cartoon, no 3D render, no CGI, no neon, no "
    "synthwave, no glowing geometric lines, no light trails, no futuristic "
    "HUD graphics, no augmented-reality overlays, no abstract digital "
    "patterns, no charts, no graphs, no data visualization. Not a "
    "data-center hallway, no server aisle, no server racks, no rack of "
    "blinking lights."
)

PROMPTS = {
    "1": (
        "Photo-realistic editorial documentary photograph, shot on a "
        "full-frame camera with a 40mm lens at f/2.5, real available factory "
        "light, not a render and not CGI: the heavy-engine assembly hall of a "
        "large industrial power-generation plant. Dominating the frame is a "
        "huge V-configuration industrial gas reciprocating engine — a "
        "generator set — sitting on a low welded steel assembly stand on a "
        "grey concrete floor. The engine block and its V-banks of cylinders "
        "are painted matte yellow-grey with honest industrial wear, oil "
        "sheen in the crevices and chipped paint on the cast edges. Along "
        "each side run fat dark exhaust manifolds wrapped in dull heat "
        "shielding, two turbochargers with bare cast-aluminium housings, and "
        "heavy black coolant hoses. Thick armoured cabling and steel conduit "
        "run in tidy bundles from a terminal box on the flank down to the "
        "floor. A large alternator housing is bolted to one end of the "
        "crankshaft, and a radiator stack stands at the far end. Two metres "
        "back, softly out of focus, a technician in a white hard hat, safety "
        "glasses and a dark work shirt stands looking at the engine, seen "
        "from behind so the face is not identifiable, one hand on a folded "
        "service manual. Cool neutral high-bay overhead lighting mixed with "
        "warm late-afternoon daylight falling in broad shafts from tall "
        "high windows on the left; nothing in the frame emits its own light, "
        "no glow, no LEDs. Shallow depth of field: the nearest cylinder bank, "
        "turbocharger and flange bolts are razor sharp, the technician and "
        "the far end of the hall melt into soft bokeh. Real optical lens "
        "blur, natural sensor noise, fine film grain, subtle vignette, "
        "tactile cast-iron and painted-metal texture, slightly off-centre "
        "casual framing, no plastic CGI sheen, no perfect symmetry. "
        "Photorealistic, extremely high detail, authentic editorial stock "
        "photography, 16:9 landscape composition, wide horizontal framing. "
        + NO_TEXT
    ),
    "2": (
        "Photo-realistic editorial photograph, shot on a full-frame camera "
        "with a 35mm lens at f/2.8, real overcast daylight, not a render and "
        "not CGI: the outdoor shipping yard of a heavy power-equipment "
        "factory. Two long rows of large containerised generator sets and "
        "gas turbine packages stand on welded steel skids on cracked asphalt, "
        "each package a big rectangular steel enclosure about three metres "
        "tall in matte grey primer and dull industrial green, its side "
        "panels bolted with visible seams, louvred ventilation grilles and "
        "hinged access doors, heavy lifting lugs welded to the top corners. "
        "Stubby exhaust stacks and short lengths of black intake duct poke "
        "out of the roofs. A mobile telescopic crane with its boom raised "
        "hangs a heavy chain sling over the nearest package, hook and "
        "shackles close to the steel. Plain grey corrugated industrial "
        "buildings and a line of stacked shipping containers sit in the "
        "background, no signage on any of them. Damp patches and shallow "
        "puddles on the asphalt reflect the flat white sky. Overcast "
        "late-afternoon daylight, soft and slightly cool, low contrast, "
        "nothing glows, no indicator lamps lit, no light streaks. Shallow "
        "depth of field: the nearest package's bolted seam and lifting lug "
        "are sharp, the second row, the crane and the buildings softening "
        "into gentle bokeh. Real lens blur, natural sensor noise, fine film "
        "grain, subtle vignette, believable weathering, rust runs and paint "
        "chips, no CGI sheen, no perfect symmetry. Photorealistic, extremely "
        "high detail, authentic editorial stock photography, 16:9 landscape "
        "composition, wide horizontal framing. " + NO_TEXT
    ),
    "3": (
        "Photo-realistic close editorial photograph, shot on a 50mm lens at "
        "f/2.2, real workshop light, not a render and not CGI: a detail of a "
        "large industrial gas turbine casing resting on a heavy steel "
        "workshop bench. In the sharp focal plane, the machined circular "
        "casing face and its bolted flange fill the right two-thirds of the "
        "frame: a ring of large hex-head steel bolts and hardened washers set "
        "into the flange, the machined metal bright where it has been faced "
        "and dull grey elsewhere, with fine circumferential tool marks, "
        "faint oil film and a little shop dust in the recesses. Curved "
        "coolant and lube-oil hard lines in dull steel run across the casing "
        "on small brackets, and a bundle of braided sensor leads disappears "
        "behind it. Every surface in frame is bare metal, primer or paint — "
        "no plate, no decal, no sticker, no tag is attached anywhere. To the left, out of focus, a fitter's hand rests on a "
        "torque wrench on the bench, glimpsed only — no face, no body in "
        "frame. Warm tungsten task lighting from a bench lamp on the left "
        "rakes across the machined flange, with cool daylight fill from a "
        "high window on the right; nothing emits its own light, no LEDs, no "
        "glow. Very shallow depth of field, the front flange and nearest "
        "bolts sharp, the rear of the casing and the workshop falling into "
        "soft bokeh. Real macro-lens bokeh, natural sensor noise, faint dust "
        "motes, fine film grain, slight chromatic aberration at frame edges, "
        "subtle vignette, framing slightly off-centre. Photorealistic, "
        "extremely high detail, professional editorial stock photography, "
        "16:9 landscape composition. " + NO_TEXT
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
    img = img.convert("RGB")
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
