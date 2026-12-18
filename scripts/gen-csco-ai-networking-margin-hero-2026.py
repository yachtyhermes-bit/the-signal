#!/usr/bin/env python3
"""Generate hero for csco-ai-networking-margin-test-2026 (fal flux/schnell).

Subject: Cisco's Q1 FY2027 print and the AI-networking margin question.
Scene chosen: CLOSE-UP OF SWITCH PORTS, FIBER AND TRANSCEIVERS on a telecom
test bench — the physical plumbing that connects AI clusters. Deliberately NOT
a data-center hallway / server aisle / racks-in-a-row composition.

  ATTEMPT 1 — Three-quarter close-up of a rack-mounted switch chassis front
  panel, dense LC fiber patch cords fanning out of SFP transceivers, cable
  management arm, technician's hand seating a transceiver, warm bench lamp.
  ATTEMPT 2 — Test-bench view of an open transceiver cage row, fiber jumpers
  in tight parallel runs into a patch panel, warm tungsten + cool daylight.
  ATTEMPT 3 — Macro on a row of SFP cages with fiber boots, one transceiver
  half-inserted, orange/aqua jacketed cable, very shallow focus.

No digital art, neon, synthwave, glowing lines, geometric abstraction, text,
logos. HARD CAP: 3 fal flux/schnell generations total (ATTEMPT 1-3).

Usage: ATTEMPT=1 /home/chino/video-venv/bin/python3 \
    scripts/gen-csco-ai-networking-margin-hero-2026.py
"""
import os
import shutil
import sys
import requests
from PIL import Image

SLUG = os.environ.get("SLUG", "csco-ai-networking-margin-test-2026")
ATTEMPT = os.environ.get("ATTEMPT", "1")
OUTPUT = f"/home/chino/thesignal/public/img/articles/{SLUG}.jpg"
BACKUP = f"/home/chino/thesignal/_backup_dist/img/articles/{SLUG}.jpg"
W, H = 1440, 810
FINAL_W, FINAL_H = 1920, 1080

NO_TEXT = (
    "The scene is completely free of any writing: no text, no letters, no "
    "numbers, no words, no signage, no labels with legible characters, no "
    "barcodes, no part numbers, no printed markings, no silkscreen text on "
    "the hardware, no nameplates, no model plates, no decals, no pictogram "
    "symbols or icons, no brand names, no logos, no watermark, no captions, "
    "no legible writing of any kind anywhere in the frame. No illustration, "
    "no digital art, no cartoon, no 3D render, no CGI, no neon, no synthwave, "
    "no glowing lines, no light trails, no fibre-optic light streaks, no "
    "holograms, no HUD graphics, no augmented-reality overlays, no abstract "
    "digital patterns, no geometric abstraction, no charts, no graphs, no "
    "data visualization, no science-fiction styling. Not a data-center "
    "hallway, no long aisle of racks, no rows of server cabinets receding "
    "into the distance, no server room wide shot."
)

PROMPTS = {
    "1": (
        "Photo-realistic editorial documentary photograph, shot on a "
        "full-frame camera with an 85mm lens at f/1.8, real available light, "
        "not a render and not CGI: an extreme close-up of a rack-mounted "
        "data-center network switch chassis on a telecom test bench. The "
        "chassis fills the frame at a three-quarter angle from the left, its "
        "matte dark grey metal faceplate crowded with two tight horizontal "
        "rows of small rectangular SFP transceiver cages, roughly forty of "
        "them, each cage holding a slim metal transceiver with a black pull "
        "tab and a short rubber fibre boot. From the seated transceivers "
        "thick bundles of thin aqua and orange fibre-optic patch cords sweep "
        "out toward the camera right, curving in dense parallel runs and "
        "gathered into a black plastic cable-management arm bolted below the "
        "chassis; the cords are slightly dusty and kinked where they have "
        "been handled, small matte plastic cable ties and a few coloured "
        "wrap tags holding them in bundles, the tags plain and blank. In the "
        "lower right, a technician's hand in a black anti-static glove "
        "presses a new transceiver into an empty port, thumb on the release "
        "latch, the hand slightly motion-blurred. Fine scratches, scuffed "
        "paint on the chassis lip, a smear of dust and one loose fibre "
        "connector lying on the bench. Warm tungsten task lamp from the "
        "upper left rakes across the metal and the glossy fibre jackets, "
        "cool daylight spill from a high window on the right; nothing in "
        "the frame emits its own light, no LEDs, no port lights glowing, no "
        "lens flare. Very shallow depth of field: the near transceivers and "
        "the fanned fibre are razor sharp, the far end of the chassis, the "
        "cable arm and the cluttered bench behind melt into creamy bokeh. "
        "Real optical blur, natural sensor noise, fine film grain, subtle "
        "vignette, slightly off-centre casual framing, authentic "
        "documentary feel, no plastic CGI sheen. Photorealistic, extremely "
        "high detail, professional editorial stock photography, 16:9 "
        "landscape composition. " + NO_TEXT
    ),
    "2": (
        "Photo-realistic editorial documentary photograph, shot on a "
        "full-frame camera with a 50mm lens at f/2.0, real bench light, not "
        "a render and not CGI: a close-up of the back of a network switch on "
        "an equipment lab bench, seen from the side at a low grazing angle so "
        "the flat metal rear panel is foreshortened almost edge-on and only a "
        "narrow strip of it shows. The frame is dominated by the fibre: a "
        "thick trunk of aqua-jacketed fibre-optic cable leaves the right-hand "
        "ports and sweeps across the middle of the frame in a tight, orderly "
        "parallel bundle, rising slightly and then breaking out at a black "
        "patch panel on the left, where dozens of individual thin cords fan "
        "apart into the connectors. The glossy jackets catch a long soft "
        "highlight along their curve and show scuffs, dust and a couple of "
        "kinks from being handled; black hook-and-loop straps and plain "
        "blank plastic tags hold the bundle together at three points, with "
        "no characters printed on them. A single loose transceiver lies on "
        "the grey bench in the soft foreground, its gold edge connector "
        "catching a small highlight, and a spare coil of cable sits deep in "
        "the background haze. Every metal and plastic surface in the frame "
        "is plain and unmarked: bare brushed metal, plain black mouldings, "
        "no printed legends, no silkscreen lettering, no model numbers, no "
        "branding anywhere. Warm amber light from a desk lamp at the left "
        "edge lights the near fibre and the bench surface, fading to cool "
        "grey shadow toward the back; nothing emits its own light, no LEDs, "
        "no glowing port indicators, no lens flare. Shallow depth of field: "
        "the fibre breakout at the patch panel and the midsection of the "
        "bundle are sharp, the panel edges and the lab wall behind soften "
        "into smooth bokeh. Real optical falloff, natural sensor noise, fine "
        "grain, slight vignette, hand-held documentary framing slightly off "
        "level. Photorealistic, extremely high detail, professional "
        "editorial stock photography, 16:9 landscape composition. " + NO_TEXT
    ),
    "3": (
        "Photo-realistic macro editorial photograph, shot on a 100mm macro "
        "lens at f/2.8, real bench light, not a render and not CGI: an "
        "extreme close-up along the front edge of a network switch, camera "
        "almost level with the ports. A single row of small rectangular "
        "transceiver cages runs diagonally across the frame from lower left "
        "to upper right, each cage a machined metal rectangle with a fine "
        "bevelled lip, seated transceivers alternating with empty bays "
        "showing the dark interior and thin gold contact fingers. One "
        "transceiver in the sharp focal plane is half withdrawn, tilted a "
        "few degrees, its plain matte black pull tab standing up, a short "
        "loop of aqua fibre hanging slack from its grey rubber boot; the "
        "neighbouring ports hold orange-jacketed cords that disappear out "
        "of frame in soft parallel lines. The transceiver bodies are "
        "completely bare: brushed zinc metal and plain black moulded "
        "plastic with no stickers, no white labels, no adhesive tags, no "
        "engraved characters, no stamped part numbers, nothing printed on "
        "them at all, and the switch faceplate around the cages is bare "
        "unpainted metal with no silkscreen markings. Dust sits in the "
        "seams, the metal shows fine tool marks and a few handling scuffs, "
        "the plastic boots slightly dulled with age. Warm low tungsten "
        "light from the left grazes the cages and throws tiny hard shadows "
        "into the empty bays, cool fill from the right keeps the shadows "
        "from going black; nothing emits its own light, no LEDs, no port "
        "lights, no glow. Very shallow depth of field: the half-seated "
        "transceiver and two bays either side are razor sharp, everything "
        "before and beyond falls away into creamy bokeh. Real macro bokeh, "
        "natural sensor noise, faint dust motes, fine film grain, slight "
        "chromatic aberration at the frame edges, subtle vignette, framing "
        "slightly off-centre. Photorealistic, extremely high detail, "
        "professional editorial stock photography, 16:9 landscape "
        "composition. " + NO_TEXT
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
    return img.resize((FINAL_W, FINAL_H), Image.Resampling.LANCZOS)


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
