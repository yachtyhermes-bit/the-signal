#!/usr/bin/env python3
"""Generate hero for smci-nvidia-control-filing-compliance-chain-2026 (fal flux/schnell).

Subject: Super Micro Computer (SMCI) as the AI server / rack integrator — the
company that assembles NVIDIA GPUs into complete liquid-cooled racks for
hyperscalers and neoclouds. Angle is the compliance / audit chain that runs
through the rack integrator's own hands and paperwork.

Scene chosen: A SERVER-INTEGRATION WAREHOUSE FLOOR, not a data centre.

  ATTEMPT 1 — integration warehouse floor, eye level: technician in anti-static
  strap and gloves cabling a tray of GPU server nodes into an open half-built
  rack; pallets of rack frames, flat-packed cardboard, tools, cable spools.
  ATTEMPT 2 — shipping dock inside a hardware integration facility:
  shrink-wrapped pallets of server chassis waiting for outbound freight,
  forklift blurred behind.
  ATTEMPT 3 — tighter, over-the-shoulder: ESD-gloved hands seating a GPU node
  tray on its rails, torque driver on the rack edge, warehouse bokeh behind.

Deliberately NOT a data-centre hallway / server aisle / rack of blinking
lights. No digital art, neon, synthwave, glowing lines, geometric abstraction,
text, logos, stickers or printed markings anywhere.

HARD CAP: 3 fal flux/schnell generations total (ATTEMPT 1-3). Never a 4th.

Usage: ATTEMPT=1 /home/chino/video-venv/bin/python3 \
    scripts/gen-smci-nvidia-control-filing-hero-20261207.py
"""
import os
import shutil
import sys
import requests
from PIL import Image

SLUG = os.environ.get("SLUG", "smci-nvidia-control-filing-compliance-chain-2026")
ATTEMPT = os.environ.get("ATTEMPT", "1")
OUTPUT = f"/home/chino/thesignal/public/img/articles/{SLUG}.jpg"
BACKUP = f"/home/chino/thesignal/_backup_dist/img/articles/{SLUG}.jpg"
W, H = 1440, 810
FINAL_W, FINAL_H = 1920, 1080

NO_TEXT = (
    "The scene is completely free of any writing: no text, no letters, no "
    "numbers, no words, no signage, no labels, no stickers, no barcodes, no "
    "part numbers, no printed markings on boxes or cardboard, no shipping "
    "labels, no packing tape with printing, no printed cardboard text, no "
    "nameplates, no manufacturer's plate, no silk-screened lettering on any "
    "server, chassis or tray, no brand names, no logos, no watermark, no "
    "captions, no legible writing of any kind anywhere. No illustration, no "
    "digital art, no cartoon, no 3D render, no CGI, no neon, no synthwave, no "
    "glowing geometric lines, no light trails, no futuristic HUD graphics, no "
    "abstract digital patterns, no charts, no graphs. Not a data centre, no "
    "data-centre hallway, no server aisle of blinking lights, no lit status "
    "LEDs, no glowing fibre optics."
)

PROMPTS = {
    "1": (
        "Photo-realistic editorial documentary photograph, shot on a full-frame "
        "camera with a 35mm lens at f/2.8, eye level, real available light, not "
        "a render and not CGI: the warehouse floor of a server-integration "
        "facility. On the right of the frame an open black steel server rack "
        "stands half-built on a wooden pallet, its side panels leaning against "
        "it, empty shelves and sliding rails visible. A technician in a dark "
        "grey work polo, black anti-static wrist strap clipped to the rack "
        "frame and grey ESD gloves is kneeling slightly, feeding a bundle of "
        "thin power and data cables with a red cable comb into a tray of "
        "matte black GPU server nodes already slotted into the rack; the back "
        "of their head and shoulder are in frame, softly out of focus, face "
        "not identifiable. The nearest node tray is tack sharp — dull "
        "anodised aluminium, deep finned heatsinks, black fan housings, rows "
        "of neat connectors, unlit. Around them the floor is busy and "
        "unromantic: stacks of plain flat-packed brown cardboard cartons on "
        "pallets, more bare rack frames wrapped in clear stretch film, a "
        "plastic spool of grey cable on the concrete, an open canvas tool "
        "bag with spanners and a torque screwdriver lying on the floor, "
        "loose cable ties. Painted grey concrete floor with scuff marks, "
        "yellowed safety line tape worn thin. Pale green industrial steel "
        "racking recedes into soft bokeh behind. Tall fluorescent high-bay "
        "lights overhead give cool even illumination with faint falloff into "
        "the aisles; nothing in the frame emits its own light, no glowing "
        "indicator lamps. Shallow depth of field: the technician's gloved "
        "hands, the nearest node tray and rack bolt heads are razor sharp; "
        "the pallets, the tool bag and the far end of the warehouse melt "
        "into bokeh. Real optical lens blur, natural sensor noise, fine film "
        "grain, subtle vignette, slightly off-centre casual framing, tactile "
        "scuffed metal and cardboard texture, no plastic CGI sheen. "
        "Photorealistic, extremely high detail, authentic editorial stock "
        "photography, 16:9 landscape composition. " + NO_TEXT
    ),
    "2": (
        "Photo-realistic editorial photograph, shot on a full-frame camera "
        "with a 40mm lens at f/2.5, real available light, not a render and not "
        "CGI: the outbound shipping dock inside a computer-hardware "
        "integration plant. In the sharp foreground left of centre, a stack "
        "of wooden pallets carries shrink-wrapped 4U rack-mount server "
        "chassis, the clear stretch film catching dull reflections, black "
        "and dark grey brushed-metal front faces stacked in tight rows, all "
        "surfaces plain and unmarked, no lights lit. A second row of taller "
        "palletised racks wrapped in film stands behind, one pallet half "
        "opened with the cardboard sleeve peeled back. To the right a dock "
        "leveller meets the open roller door, grey daylight spilling in from "
        "the wet asphalt outside. A forklift, dark orange, sits deep in the "
        "background in soft bokeh, its mast and forks just readable, no "
        "driver's face visible. Every cardboard surface in the frame is "
        "plain unprinted kraft brown or covered entirely by clear stretch "
        "film: completely blank faces, no stamps, no printed shipping "
        "marks, no ink of any kind on any box. The building interior is plain grey steel "
        "cladding, a scuffed concrete slab with rubber tyre marks and a "
        "painted aisle line worn through. Overcast late-afternoon daylight "
        "from the open door mixed with cool fluorescent strips overhead, "
        "low contrast, nothing glows. Shallow depth of field: the nearest "
        "pallet's film wrap, corner boards and chassis edges are sharp; the "
        "rear pallets and the forklift dissolve into gentle bokeh. Real "
        "lens blur, natural sensor noise, fine film grain, subtle vignette, "
        "believable warehouse wear and dust, no CGI sheen, no perfect "
        "symmetry. Photorealistic, extremely high detail, authentic "
        "editorial stock photography, 16:9 landscape composition, wide "
        "horizontal framing. " + NO_TEXT
    ),
    "3": (
        "Photo-realistic close editorial photograph, shot on a 50mm lens at "
        "f/2.2, real warehouse light, not a render and not CGI: over-the-"
        "shoulder detail of a technician racking a GPU server node. The "
        "sharp focal plane holds two grey-gloved hands pushing a flat "
        "aluminium tray of GPU server nodes along its slide rails into an "
        "open black rack chassis: the tray faceplate is plain brushed "
        "aluminium with a perforated grill and two unlit latches, the rails "
        "bright where they have been used, the rack's hex bolts and cage "
        "nuts crisp in the foreground. A black anti-static wrist strap "
        "curls from the nearer wrist to a clip on the rack frame. The "
        "technician's dark work sleeve and shoulder are in frame at the left "
        "edge, cut off by the frame, no face visible. Behind, well out of "
        "focus, the warehouse floor falls away into pale bokeh: a pallet of "
        "flat-packed cartons, the blurred upright of another rack frame, and "
        "the soft oval glow of a high-bay fluorescent fitting on the ceiling. "
        "Cool neutral industrial light from above, low contrast, muted "
        "natural colour, honest dust on the rack shelf, fine scratches on "
        "the anodised aluminium. Very shallow depth of field, real optical "
        "bokeh, natural sensor noise, fine film grain, subtle vignette, "
        "framing slightly off-centre. Photorealistic, extremely high detail, "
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
    model = os.environ.get("MODEL", "fal-ai/flux/schnell")
    print(f"Generating image with {model}...")
    args = {
        "prompt": prompt,
        "image_size": {"width": W, "height": H},
        "num_inference_steps": 4 if "schnell" in model else 28,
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
