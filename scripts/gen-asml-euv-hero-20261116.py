#!/usr/bin/env python3
"""Generate hero for asml-euv-monopoly-ai-capex-order-book-2026 (fal flux/schnell).

Subject: ASML / EUV lithography — the only machines that pattern the most
advanced AI chips. Scene: precision engineering at human scale inside a bright
cleanroom. Deliberately NOT a data centre / server room, NOT neon sci-fi.

HARD CAP: 3 fal flux/schnell generations total (ATTEMPT 1-3). Never a 4th.

Usage: ATTEMPT=1 /home/chino/video-venv/bin/python3 \
    scripts/gen-asml-euv-hero-20261116.py
"""
import os
import shutil
import sys
import requests
from PIL import Image

SLUG = os.environ.get("SLUG", "asml-euv-monopoly-ai-capex-order-book-2026")
ATTEMPT = os.environ.get("ATTEMPT", "1")
OUTPUT = f"/home/chino/thesignal/public/img/articles/{SLUG}.jpg"
BACKUP = f"/home/chino/thesignal/_backup_dist/img/articles/{SLUG}.jpg"
W, H = 1440, 810
FINAL_W, FINAL_H = 1536, 864

NO_TEXT = (
    "The scene contains no writing at all: no text, no letters, no numbers, "
    "no words, no signage, no labels, no stickers, no badges with lettering, "
    "no screen showing characters, no brand names, no manufacturer logos, no "
    "watermark, no captions. No illustration, no digital art, no cartoon, no "
    "3D render, no CGI, no neon, no synthwave, no glowing geometric lines, no "
    "light trails, no futuristic HUD graphics, no holograms, no abstract "
    "digital patterns, no charts or graphs. Not a data centre, no server "
    "room, no server racks, no server aisle, no glowing fibre optics."
)

PROMPTS = {
    "1": (
        "Professional stock photograph, realistic photo, shot on 50mm at "
        "f/2.8, 16:9 landscape. Inside a bright modern semiconductor fab "
        "cleanroom with pale grey walls, a pale yellow-white ceiling and "
        "large ceiling light panels. In the right half of the frame, a "
        "lithography engineer in a white full-body cleanroom coverall with "
        "the hood up stands seen from behind at three-quarter angle, "
        "leaning slightly forward, both gloved hands resting on the edge of "
        "a large horizontal optical assembly bay. The assembly is a big "
        "polished stainless-steel and matte-grey machine body the size of a "
        "small car, with a hinged panel lifted open to reveal a deep "
        "circular mirror and lens barrel inside, ringed by precision "
        "adjustment screws and thin cabling. In the left third, in softer "
        "focus, another engineer crouches beside a second machine module. "
        "The floor is a clean pale grey epoxy with a faint seam grid. "
        "Cool neutral industrial lighting, honest wear and a little dust on "
        "the machine surfaces, realistic reflections on polished metal, "
        "natural colour, calm documentary mood, nothing dramatic. Shallow "
        "depth of field with real optical bokeh, sensor noise, fine film "
        "grain, subtle vignette. Faces not visible. " + NO_TEXT
    ),
    "2": (
        "Professional stock photograph, realistic photo, documentary style, "
        "shot on 35mm at f/4, 16:9 landscape, handheld, available light. "
        "Interior of a working semiconductor lithography cleanroom, mid-shot "
        "from just behind and beside a large tool. In the sharp foreground "
        "left, the open service bay of a lithography machine: a heavy matte "
        "dark-grey machined aluminium frame with visible hex bolts, a "
        "stainless linear rail, a bundle of black and grey cables in a "
        "braided sleeve clamped to the frame, a small black pneumatic "
        "cylinder, and inside the bay a shallow polished metal optical "
        "housing with a circular glass element catching a soft highlight. "
        "The metal is slightly dusty and shows fine scratches and "
        "fingerprints, not glossy. Behind it in the mid-ground, seen from "
        "behind and slightly above, an engineer in a loose white cleanroom "
        "coverall with the hood up leans over the open bay with one gloved "
        "hand on the frame edge, face completely hidden by the hood, body "
        "softly out of focus. Beyond them, the cleanroom recedes into pale "
        "grey walls, tiled epoxy floor with seam lines, and other white "
        "panel-clad machine housings, all slightly soft. Flat cool white "
        "overhead lighting, low contrast, muted natural colour, faint haze "
        "in the air, unglamorous and believable. Real lens blur, sensor "
        "noise, fine grain, slight vignette. " + NO_TEXT
    ),
    "3": (
        "Professional stock photograph, realistic photo, shot on 100mm macro "
        "at f/2.8, 16:9 landscape, tripod, available light. Extreme detail "
        "view inside an open semiconductor lithography tool: a bare "
        "mirror-polished 300 millimetre silicon wafer rests flat on a dark "
        "grey ceramic vacuum chuck, its surface catching a faint soft "
        "rainbow iridescence at the edge but otherwise blank and clean. The "
        "chuck sits in a recessed machined aluminium well with fine "
        "toleranced edges, a few tiny hex screws, and a thin black flat "
        "ribbon cable running out of frame to the left. The surrounding "
        "machine surfaces are matte grey anodised metal and brushed "
        "stainless steel, with faint dust specks, a small scuff, and one "
        "short smear where a glove touched it. Behind, softly out of focus "
        "in pale grey bokeh, the interior wall of the tool and a sliver of "
        "the cleanroom floor. Flat neutral overhead light with gentle "
        "falloff, no glare, low contrast, muted cool colour, quiet "
        "documentary realism, unglamorous industrial detail. Very shallow "
        "depth of field, real optical blur, sensor noise, fine grain, "
        "subtle vignette. No people in frame. " + NO_TEXT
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
    print(f"Generating image with {os.environ.get('MODEL', 'fal-ai/flux/schnell')}...")
    model = os.environ.get("MODEL", "fal-ai/flux/schnell")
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
        print(f"ERROR: no prompt for ATTEMPT={ATTEMPT} (hard cap: 1-3)")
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
