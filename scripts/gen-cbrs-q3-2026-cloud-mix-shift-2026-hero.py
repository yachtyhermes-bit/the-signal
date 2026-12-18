#!/usr/bin/env python3
"""Generate hero for cbrs-q3-2026-cloud-mix-shift-2026 (fal flux/schnell).

Subject: Cerebras Systems wafer-scale AI chips — a giant silicon wafer as the
hero object, shot like real editorial stock photography in a semiconductor
cleanroom / inspection bay. NOT a data center, NOT abstract art.

  ATTEMPT 1 — Macro: 300mm wafer resting on a precision inspection stage,
  iridescent diffraction, die grid, shallow DOF, gloved hand at edge.
  ATTEMPT 2 — Gloved hands holding the wafer up to cleanroom light, amber/cool
  mix, inspection bench and FOUP bokeh behind.
  ATTEMPT 3 — Wafer held vertically by gloved fingertips, straight-on, full
  iridescent face, long lenses, softer background.

Deliberately NOT a data-center hallway / server aisle / server room. No digital
art, neon, synthwave, glowing lines, geometric abstraction, text, logos.

HARD CAP: 3 fal flux/schnell generations total (ATTEMPT 1-3). Never a 4th.

Usage: ATTEMPT=1 /home/chino/video-venv/bin/python3 \
    scripts/gen-cbrs-q3-2026-cloud-mix-shift-2026-hero.py
"""
import os
import shutil
import sys

import requests
from PIL import Image

SLUG = os.environ.get("SLUG", "cbrs-q3-2026-cloud-mix-shift-2026")
ATTEMPT = os.environ.get("ATTEMPT", "1")
OUTPUT = f"/home/chino/thesignal/public/img/articles/{SLUG}.jpg"
BACKUP = f"/home/chino/thesignal/_backup_dist/img/articles/{SLUG}.jpg"
W, H = 1440, 810
FINAL_W, FINAL_H = 1920, 1080

NO_TEXT = (
    "The scene is completely free of any writing: no text, no letters, no "
    "numbers, no words, no signage, no labels, no stickers, no barcodes, no "
    "part numbers, no printed markings, no laser-scribed characters, no "
    "silkscreen text, no nameplates, no equipment model plates, no decals, no "
    "pictogram symbols or icons on any machine or wall, no brand names, no "
    "logos, no watermark, no captions, no legible writing of any kind "
    "anywhere. No illustration, no digital art, no cartoon, no 3D render, no "
    "CGI, no neon, no synthwave, no glowing lines, no light trails, no "
    "holograms, no futuristic HUD graphics, no augmented-reality overlays, no "
    "abstract digital patterns, no geometric abstraction, no charts, no "
    "graphs, no data visualization, no science-fiction styling. Not a "
    "data-center hallway, no server aisle, no server racks, no rack of "
    "blinking lights, no rows of computers."
)

WAFER = (
    "The wafer is a single enormous 300mm polished silicon disc about 30cm "
    "across, its face covered edge to edge in a dense grid of thousands of "
    "tiny identical rectangular processor dies separated by fine scribe "
    "lines, the aluminium top metal layers catching pin-sharp specular "
    "glints; the circular rim is ground flat with a small orientation notch. "
    "Across the whole mirror surface the light breaks into strong iridescent "
    "rainbow diffraction bands — oil-slick violet, cyan, green and rose "
    "rippling over the die grid — so it unmistakably reads as an advanced "
    "silicon wafer, never as a plain metal plate or a mirror."
)

PROMPTS = {
    "1": (
        "Photo-realistic macro editorial photograph, shot on a 100mm macro "
        "lens at f/2.8 on a full-frame camera, real available cleanroom light, "
        "not a render and not CGI: inside a semiconductor fabrication plant's "
        "wafer inspection bay. A single enormous polished silicon wafer lies "
        "flat on the brushed stainless-steel vacuum chuck of a precision "
        "wafer inspection stage, angled slightly off-axis so the near rim "
        "sweeps across the lower third of the frame and the disc fills the "
        "centre and right of the image. " + WAFER + " "
        "The chuck beneath it is machined aluminium with fine concentric "
        "tooling marks and a few small vacuum ports; a matte dark anodised "
        "carrier arm enters from the left edge. A white nitrile-gloved hand "
        "rests lightly on the wafer's far rim, fingertips only, steadying it — "
        "slightly soft, no face and no person visible in frame. Behind and "
        "above, deeply out of focus, the pale grey cleanroom wall dissolves "
        "into haze with a soft amber glow from sodium cleanroom lighting and "
        "a cooler white pool from a laminar-flow hood directly overhead, "
        "raking across the wafer face and pulling one long clean specular "
        "highlight across the die grid. Nothing in the frame emits its own "
        "light — no LEDs, no glow, no lens flare. Very shallow depth of "
        "field: the near rim and the nearest dies are razor sharp, the far "
        "half of the wafer and the background melt into creamy optical "
        "bokeh. Real macro-lens bokeh, natural sensor noise, fine film grain, "
        "faint dust motes in the air, slight chromatic aberration at the "
        "frame edges, subtle vignette, framing slightly off-centre and "
        "casual, authentic documentary feel, no plastic CGI sheen, no perfect "
        "symmetry. Photorealistic, extremely high detail, professional "
        "editorial stock photography, 16:9 landscape composition. " + NO_TEXT
    ),
    "2": (
        "Photo-realistic editorial documentary photograph, shot on a "
        "full-frame camera with an 85mm lens at f/2.0, real available "
        "cleanroom light, not a render and not CGI: inside a semiconductor "
        "fabrication cleanroom at a wafer inspection bench. In the sharp "
        "focal plane, filling the centre of the frame, two hands in white "
        "nitrile cleanroom gloves hold a single enormous polished silicon "
        "wafer up toward the light at a shallow three-quarter angle, gripping "
        "only its very outer edge so almost the entire disc face is visible. "
        + WAFER + " "
        "The gloved fingers are clean and slightly soft at the edges of the "
        "frame; the arms in a white cleanroom coverall sleeve are cut off by "
        "the frame edge, no face and no head visible anywhere. Immediately "
        "behind the wafer, thrown out of focus, an open black wafer carrier "
        "cassette stands on the bench with a dozen more mirror-polished "
        "discs slotted upright, their edges catching thin bright lines of "
        "amber light; further back a stainless wafer-handling load port and "
        "pale cleanroom wall panels dissolve into warm haze. Warm "
        "amber-yellow cleanroom light fills the room and glows along the "
        "wafer rim, while a cooler white beam from a laminar-flow hood above "
        "picks out the die grid; nothing in the frame emits its own light, "
        "no LEDs, no glow, no lens flare. Shallow depth of field: the wafer "
        "face and its near rim are razor sharp, the gloves, cassette and "
        "background melt into smooth creamy bokeh. Real optical lens blur, "
        "natural sensor noise, fine film grain, subtle vignette, slightly "
        "off-centre casual framing, authentic documentary feel, no plastic "
        "CGI sheen, no perfect symmetry. Photorealistic, extremely high "
        "detail, professional editorial stock photography, 16:9 landscape "
        "composition, wide horizontal framing. " + NO_TEXT
    ),
    "3": (
        "Photo-realistic editorial photograph, shot on a full-frame camera "
        "with a 200mm telephoto at f/2.8, real available cleanroom light, not "
        "a render and not CGI: inside a semiconductor cleanroom, a technician "
        "in a white cleanroom coverall and white nitrile gloves holds a "
        "single enormous polished silicon wafer vertically by its rim, "
        "fingertips on the edge only, presenting the full circular face "
        "almost square-on to the camera. The disc is centred slightly right "
        "of frame and dominates the composition. " + WAFER + " "
        "The technician is cropped at the shoulders and chest, out of focus, "
        "wearing a white hood and face mask turned away so no face is "
        "visible or in focus. Behind them the cleanroom recedes into warm "
        "amber haze: soft pale wall panels, the blurred dark rectangle of a "
        "wafer-handling tool, one out-of-focus rack of slotted wafer pods "
        "whose edges glint. Warm amber room light from the sides and a cool "
        "white key from a ceiling fixture raking across the wafer, giving a "
        "clean blue-white specular streak and warm amber counter-light on "
        "the opposite rim; nothing in the frame emits its own light, no "
        "LEDs, no glow, no flare. Shallow depth of field from the long lens: "
        "the wafer face is razor sharp while the technician's torso and the "
        "whole room soften into creamy compressed bokeh. Real telephoto "
        "rendering, natural sensor noise, fine film grain, subtle vignette, "
        "slightly off-centre casual framing, authentic documentary feel, no "
        "plastic CGI sheen, no perfect symmetry. Photorealistic, extremely "
        "high detail, professional editorial stock photography, 16:9 "
        "landscape composition. " + NO_TEXT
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
    with open("/home/chino/thesignal/.last_hero_prompt.txt", "a") as fh:
        fh.write(f"\n\n=== {SLUG} ATTEMPT {ATTEMPT} ===\n{prompt}\n")
    img = generate(prompt, OUTPUT)
    img = img.convert("RGB")
    img = crop_to_16x9(img)
    quality = 92
    img.save(OUTPUT, "JPEG", quality=quality, optimize=True)
    size = os.path.getsize(OUTPUT)
    while size > 480000 and quality > 60:
        quality -= 4
        img.save(OUTPUT, "JPEG", quality=quality, optimize=True)
        size = os.path.getsize(OUTPUT)
    print(f"Saved final hero: {OUTPUT}  dimensions={img.size}  bytes={size}  q={quality}")
    os.makedirs(os.path.dirname(BACKUP), exist_ok=True)
    shutil.copy(OUTPUT, BACKUP)
    print(f"Mirrored to {BACKUP}")


if __name__ == "__main__":
    main()
