#!/usr/bin/env python3
"""Generate hero for nvda-huang-resignation-ceo-transition-2026 (fal flux/schnell).

Subject: a founder-CEO departing a chip company after 33 years; the board has
named an interim CEO and a first-ever independent chair. Human-scale corporate
scene, NOT a data center, NOT a server room, NOT abstract/digital art.

  ATTEMPT 1 — The morning after: a quiet corner executive office, empty leather
  chair behind a large wooden desk, a single large silicon wafer propped on a
  stand catching window light, a few cardboard moving boxes by floor-to-ceiling
  windows with a hazy city skyline beyond.
  ATTEMPT 2 — An empty boardroom at golden hour: long polished table, one chair
  pulled back, a closed laptop and a bowl of water glasses, tall windows, warm
  available light.
  ATTEMPT 3 — The hand-off: a silicon wafer held in two hands over a boardroom
  table, shallow depth of field, blurred executives in the background by the
  windows.

Deliberately NOT a data-center hallway / server aisle / server room. No digital
art, neon, glowing lines, geometric abstraction, text, logos.

HARD CAP: 3 fal flux/schnell generations total (ATTEMPT 1-3). Never a 4th.

Usage: ATTEMPT=2 /home/chino/video-venv/bin/python3 \
    scripts/gen-nvda-ceo-transition-hero-20261112.py
"""
import os
import shutil
import sys
import requests
from PIL import Image

SLUG = os.environ.get("SLUG", "nvda-huang-resignation-ceo-transition-2026")
ATTEMPT = os.environ.get("ATTEMPT", "1")
OUTPUT = f"/home/chino/thesignal/public/img/articles/{SLUG}.jpg"
BACKUP = f"/home/chino/thesignal/_backup_dist/img/articles/{SLUG}.jpg"
W, H = 1440, 810
FINAL_W, FINAL_H = 1920, 1080

NO_TEXT = (
    "The scene is completely free of any writing: no text, no letters, no "
    "numbers, no words, no signage, no labels, no sticky notes, no printed "
    "documents, no paper with writing, no whiteboard writing, no nameplates, "
    "no door plates, no calendar, no book spines with titles, no packaging "
    "print, no barcodes, no brand names, no logos of any kind, no watermark, "
    "no captions, no legible writing anywhere in the frame. No illustration, "
    "no digital art, no cartoon, no 3D render, no CGI, no neon, no synthwave, "
    "no glowing lines, no light trails, no holograms, no futuristic HUD "
    "graphics, no augmented-reality overlays, no abstract digital patterns, "
    "no geometric abstraction, no charts, no graphs, no data visualization, "
    "no science-fiction styling. Not a data-center hallway, no server aisle, "
    "no server racks, no rack of blinking lights, no rows of computers, no "
    "cable trays."
)


PROMPTS = {
    "1": (
        "Photo-realistic editorial documentary photograph, shot on a full-frame "
        "camera with an 85mm lens at f/2.0, real available daylight through the "
        "windows, not a render and not CGI: a quiet corner executive office on "
        "the morning after a long-serving chief executive has cleared out. In "
        "the centre-left of the frame, in the sharp focal plane, a heavy dark "
        "brown leather executive chair stands empty behind a large old wooden "
        "desk, the chair pushed slightly back and turned a little to one side, "
        "the leather creased and softened by years of use, its seat still "
        "holding a faint hollow. On the desk sits a single large polished "
        "silicon wafer, about 30cm across, propped upright on a small dark "
        "wooden display stand, its mirror-grey face turned toward the window "
        "so the low morning sun breaks across it in a soft iridescent rainbow "
        "diffraction sheen; the desk surface around it is otherwise bare "
        "except for a plain glass tumbler of water and the worn oval mark left "
        "by a removed laptop. In the right third of the frame, a stack of "
        "three plain unmarked brown cardboard moving boxes, one open with "
        "folded cardboard flaps, a coil of packing tape and a roll of bubble "
        "wrap resting on top, no printing or markings on any of them. Behind, "
        "floor-to-ceiling windows run the full height of the wall, their thin "
        "brushed-metal mullions dividing a hazy pale city skyline of low "
        "office towers far below, softened by morning haze and a slight mist "
        "on the glass. Warm low sun rakes in from the right and lays long soft "
        "shadows across the wooden floor and up the side of the boxes, while "
        "cool daylight fills the room from the left; nothing in the frame "
        "emits its own light, no lamps switched on, no glow, no lens flare. "
        "Very shallow depth of field: the wafer, the empty chair and the near "
        "corner of the desk are razor sharp, the boxes soften and the window "
        "wall and skyline melt into smooth creamy bokeh. Real optical lens "
        "blur, natural sensor noise, fine film grain, subtle vignette, "
        "slightly off-centre casual framing, authentic editorial documentary "
        "feel, a faint smell of dust and paper in the air, no plastic CGI "
        "sheen, no perfect symmetry. Photorealistic, extremely high detail, "
        "professional editorial stock photography, 16:9 landscape composition, "
        "wide horizontal framing. " + NO_TEXT
    ),
    "2": (
        "Photo-realistic editorial documentary photograph, shot on a full-frame "
        "camera with an 85mm lens at f/2.0, real available light, not a render "
        "and not CGI: an empty corporate boardroom in the late afternoon at "
        "golden hour, in the moments after a meeting has ended and everyone "
        "has filed out. A long polished dark-walnut conference table runs from "
        "the lower left of the frame toward the tall windows in the "
        "background, its surface mirror-smooth and catching a long warm "
        "streak of low sun. At the near end of the table, in the sharp focal "
        "plane, one high-backed black leather chair is pulled back and turned "
        "away from the table at a slight angle, as though someone stood up and "
        "left in a hurry. A closed matte-black laptop sits squarely on the "
        "table near that chair, and just beyond it a plain glass bowl holding "
        "half a dozen upturned water glasses, one glass still half full with a "
        "faint ring of condensation on the table beneath it. Further down the "
        "table, out of focus, a few more high-backed chairs are pushed in "
        "neatly. The room's far wall is all glass, floor to ceiling, with slim "
        "dark mullions, looking out over a hazy city of mid-rise towers in "
        "warm amber haze; thin sheer blinds hang at the edges drawn partly "
        "closed. The last low sun comes through those windows at a steep angle "
        "and floods the table top and the near chair in rich warm gold, "
        "leaving the ceiling and the far corners of the room in deep soft "
        "shadow; nothing in the frame emits its own light, no ceiling lights "
        "are on, no glow, no lens flare. Shallow depth of field: the pulled-"
        "back chair, the closed laptop and the near water glasses are razor "
        "sharp, the far end of the table and the window wall dissolve into "
        "creamy bokeh with soft round highlights. Real optical lens blur, "
        "natural sensor noise, fine film grain, gentle highlight roll-off, "
        "subtle vignette, framing slightly off-centre, authentic documentary "
        "feel, no plastic CGI sheen, no perfect symmetry. Photorealistic, "
        "extremely high detail, professional editorial stock photography, 16:9 "
        "landscape composition, wide horizontal framing. " + NO_TEXT
    ),
    "3": (
        "Photo-realistic editorial documentary photograph, shot on a full-frame "
        "camera with an 85mm lens at f/1.8, real available window light, not a "
        "render and not CGI: a quiet hand-off moment in a corporate boardroom. "
        "In the centre of the frame, in the sharp focal plane, two pairs of "
        "adult hands meet over a polished dark wooden conference table: an "
        "older hand on the left, its skin lined and its cuff a plain white "
        "shirt sleeve under a dark navy suit jacket, and a younger hand on the "
        "right in a pale blue shirt cuff, both carefully holding a single large "
        "polished silicon wafer flat between them, thumbs at the rim, the "
        "disc horizontal like a tray. The wafer is about 30cm across, silver-"
        "grey mirror-polished silicon, its face covered in a faint dense grid "
        "of tiny rectangular device cells that catch the light as fine "
        "specular glints, with a soft iridescent rainbow sheen sliding across "
        "the surface where the window light hits it at a shallow angle; a flat "
        "ground edge and a small orientation notch are visible on the rim. The "
        "hands and the wafer are lit by warm low afternoon sun coming in from "
        "the tall windows on the right, which throws soft short shadows of the "
        "fingers across the disc and across the table. Behind them, well out "
        "of focus, three or four people in dark business attire stand near "
        "those tall windows, their shapes reduced to soft blurred silhouettes "
        "against the bright warm glass, one of them mid-gesture; beyond the "
        "glass a hazy city skyline fades into pale gold haze. Nothing in the "
        "frame emits its own light, no screens, no glow, no lens flare. Very "
        "shallow depth of field: the wafer face, the fingertips and the near "
        "edge of the table are razor sharp, the suits, the blurred figures and "
        "the windows melt into smooth creamy bokeh. Real optical lens blur, "
        "natural sensor noise, fine film grain, slight chromatic aberration at "
        "the frame edges, subtle vignette, framing slightly off-centre, "
        "authentic documentary feel, no plastic CGI sheen, no perfect "
        "symmetry. Photorealistic, extremely high detail, professional "
        "editorial stock photography, 16:9 landscape composition, wide "
        "horizontal framing. " + NO_TEXT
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
