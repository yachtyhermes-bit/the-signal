#!/usr/bin/env python3
"""Generate hero for nvda-datacenter-permitting-risk-2026 (fal flux/schnell).

Story: the AI buildout's binding constraint has moved from chips to land,
power and permits. Scene must read as real editorial photography of
infrastructure meeting farmland -- NOT a data center.

  ATTEMPT 1 -- wide dusk editorial: steel skeleton of an enormous
  warehouse-scale building on the edge of farmland, two tower cranes,
  high-voltage transmission lines and a lattice pylon crossing the field,
  a lone pickup truck on a dirt access road, warm low sun and cool blue sky.
  ATTEMPT 2 -- rural electrical substation at golden hour, half-built
  industrial shell behind it.
  ATTEMPT 3 -- county-scale industrial park at dawn, steel framing and
  power pylons, low mist.

Deliberately NOT a server room / data-center hallway / server aisle / racks.
No digital art, neon, synthwave, glowing lines, geometric abstraction, text,
logos, watermarks.

HARD CAP: 3 fal flux/schnell generations total (ATTEMPT 1-3). Never a 4th.

Usage: ATTEMPT=1 /home/chino/video-venv/bin/python3 \
    scripts/gen-nvda-permitting-hero-20261105.py
"""
import os
import shutil
import sys
import requests
from PIL import Image

SLUG = os.environ.get("SLUG", "nvda-datacenter-permitting-risk-2026")
ATTEMPT = os.environ.get("ATTEMPT", "1")
OUTPUT = f"/home/chino/thesignal/public/img/articles/{SLUG}.jpg"
BACKUP = f"/home/chino/thesignal/_backup_dist/img/articles/{SLUG}.jpg"
W, H = 1440, 810
FINAL_W, FINAL_H = 1536, 864

NO_TEXT = (
    "The scene is completely free of any writing: no text, no letters, no "
    "numbers, no words, no signage, no road signs, no billboards, no labels, "
    "no number plates, no logos, no brand marks, no watermark, no captions, "
    "no legible writing of any kind anywhere. No illustration, no digital "
    "art, no cartoon, no 3D render, no CGI, no concept art, no matte "
    "painting, no neon, no synthwave, no glowing geometric lines, no light "
    "trails, no futuristic HUD graphics, no augmented-reality overlays, no "
    "abstract digital patterns, no charts, no graphs, no data visualization. "
    "Not a data-center hallway, no server room, no server aisle, no server "
    "racks, no rack of blinking lights, no glass-walled tech campus."
)

PROMPTS = {
    "1": (
        "Photo-realistic editorial landscape photograph, shot on a full-frame "
        "camera with a 35mm lens at f/4, real late-afternoon available light, "
        "not a render and not CGI: a vast industrial construction site at the "
        "edge of open farmland, seen wide from a slightly raised vantage "
        "point on a gravel verge. Dominating the middle distance, the bare "
        "steel skeleton of an enormous warehouse-scale building: dozens of "
        "tall galvanised I-beam columns and roof trusses in a long repeating "
        "grid, no walls or cladding yet, the frame reading as a black lattice "
        "against the sky, a few loose bundles of steel joists and stacked "
        "insulation panels on the graded earth beside it. Two tall tower "
        "cranes rise above the frame, one nearer with its jib swung across "
        "the skeleton, both dark silhouettes with visible lattice masts, "
        "counterweights and hanging hook blocks; a third smaller mobile crane "
        "sits low near a pile of steel. In the right third of the frame, a "
        "run of high-voltage transmission lines crosses the field on four "
        "slender steel poles, the conductors sagging in long catenary curves, "
        "and behind them a tall steel lattice pylon stands against the sky. "
        "A single white pickup truck, small in the frame, sits on a pale dirt "
        "access road that curves through the foreground scrub toward the "
        "site, a thin plume of dust hanging behind it. Foreground: rough "
        "brown pasture grass, a wire fence line, patches of bare graded soil "
        "and tyre ruts. Sky: warm low sun just above the horizon on the left "
        "throwing amber light across the steel and the dust, grading into a "
        "cool deep-blue dusk sky overhead with a few thin streaked clouds. "
        "Nothing in the frame emits its own light, no floodlights on, no "
        "glow, no LED. Real optical depth of field with the truck and "
        "foreground fence slightly soft and the steel frame crisp, natural "
        "sensor noise, fine film grain, subtle vignette, honest weathered "
        "steel and mud texture, slightly off-centre casual framing, no "
        "plastic CGI sheen, no perfect symmetry, no oversaturation. "
        "Photorealistic, extremely high detail, authentic editorial stock "
        "photography, 16:9 landscape composition, wide horizontal framing. "
        + NO_TEXT
    ),
    "2": (
        "Photo-realistic editorial photograph, shot on a full-frame camera "
        "with a 50mm lens at f/5.6, real golden-hour daylight, not a render "
        "and not CGI: a rural high-voltage electrical substation on flat "
        "farmland at golden hour. In the middle distance, a fenced compound "
        "of grey steel lattice gantries, tall porcelain insulators and rows "
        "of silver air-break disconnect switches, with transformers on "
        "concrete pads and thick buswork running between them; the compound "
        "is ringed by a chain-link fence with a low earthen berm. Directly "
        "behind it, half-built and unclad, the steel skeleton of a large "
        "industrial shell rises: a grid of dark I-beam columns and roof "
        "trusses with open sides, a crane's jib just visible at the top "
        "edge. In the foreground, a narrow asphalt access road with a "
        "shallow puddle leads in from the left past mown grass and a "
        "weathered wooden fence post. Warm low sun from the right rakes "
        "across the steel and the insulators, casting long shadows toward "
        "the camera, while the sky above grades from pale amber at the "
        "horizon to cool blue-grey; a few birds in the distance. Nothing "
        "emits its own light, no indicator lamps lit, no glow, no light "
        "streaks. Shallow depth of field: the fence and road edge in front "
        "are soft, the substation gantries and the steel shell sharp, the "
        "far treeline melting into gentle bokeh. Real lens blur, natural "
        "sensor noise, fine film grain, subtle vignette, believable "
        "weathering, rust streaks on the steel, dust on the concrete, no CGI "
        "sheen, no perfect symmetry. Photorealistic, extremely high detail, "
        "authentic editorial stock photography, 16:9 landscape composition, "
        "wide horizontal framing. " + NO_TEXT
    ),
    "3": (
        "Photo-realistic editorial photograph, shot on a full-frame camera "
        "with a 35mm lens at f/4, real dawn light, not a render and not CGI: "
        "a wide view across a county-scale industrial park under "
        "construction at first light. Rows of unclad steel building frames "
        "stand in a flat grid receding into low ground mist, their dark "
        "I-beam columns and roof trusses repeating toward the horizon; "
        "stacks of steel decking, pallets of blockwork and a parked "
        "telehandler sit between them on graded gravel. To the left, two "
        "tall steel lattice power pylons carry high-voltage lines diagonally "
        "across the frame, the conductors disappearing into the mist. A "
        "gravel haul road runs from the lower right toward the buildings, "
        "still wet with dew and catching pale light, with faint tyre tracks. "
        "Foreground: rough grass verge, a sagging wire fence, a lone "
        "temporary site cabin with a plain grey exterior and no lettering "
        "off to the right edge. The sun is just below or on the horizon "
        "behind thin cloud, so the light is soft and cool grey-blue with a "
        "faint warm rim on the upper steel; the mist flattens the "
        "background into pale layers. Nothing emits its own light, no site "
        "floodlights on, no glow, no light trails. Moderate depth of field "
        "with the nearest steel columns crisp and the distant frames "
        "softening into mist, natural sensor noise, fine film grain, subtle "
        "vignette, honest damp gravel and rusted steel texture, slightly "
        "off-centre framing, no plastic CGI sheen, no perfect symmetry, no "
        "oversaturation. Photorealistic, extremely high detail, authentic "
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
    img = generate(prompt, OUTPUT)
    img = img.convert("RGB")
    img = crop_to_16x9(img)
    quality = 92
    img.save(OUTPUT, "JPEG", quality=quality, optimize=True)
    size = os.path.getsize(OUTPUT)
    while size > 380000 and quality > 60:
        quality -= 4
        img.save(OUTPUT, "JPEG", quality=quality, optimize=True)
        size = os.path.getsize(OUTPUT)
    print(f"Saved final hero: {OUTPUT}  dimensions={img.size}  bytes={size}  q={quality}")
    os.makedirs(os.path.dirname(BACKUP), exist_ok=True)
    shutil.copy(OUTPUT, BACKUP)
    print(f"Mirrored to {BACKUP}")


if __name__ == "__main__":
    main()
