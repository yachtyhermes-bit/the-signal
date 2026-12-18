#!/usr/bin/env python3
"""Hero for dell-ai-server-backlog-2026 (fal flux/schnell) — FACTORY FLOOR.

Subject: Dell Technologies' AI server business and its record $132B AI backlog —
demand outstripping manufacturing capacity.

Scene: a real electronics MANUFACTURING / ASSEMBLY FLOOR, not a data centre. A
technician in an anti-static smock inspecting or guiding a rack-mounted server
chassis onto an assembly line / overhead conveyor / test workstation. Shallow
depth of field, industrial plant lighting, honest factory textures.

Hard negatives: no data-centre hallway, no aisle of server racks, no neon, no
glowing lines, no digital/abstract art, no geometric patterns, no text/logos.

Usage:
  ATTEMPT=1 /home/chino/video-venv/bin/python3 scripts/gen-dell-ai-server-backlog-hero.py
"""
import os
import requests
from PIL import Image

SLUG = os.environ.get("SLUG", "dell-ai-server-backlog-2026")
ATTEMPT = os.environ.get("ATTEMPT", "1").strip()
OUTPUT = f"/home/chino/thesignal/public/img/articles/{SLUG}.jpg"
BACKUP = f"/home/chino/thesignal/_backup_dist/img/articles/{SLUG}.jpg"
MAX_BYTES = 400_000


def load_fal_key():
    for path in ("/home/chino/hermes-workspace/studio-api/.env",
                 "/home/chino/video_output/.fal_real"):
        if not os.path.exists(path):
            continue
        try:
            with open(path) as f:
                for line in f:
                    s = line.strip()
                    if s.startswith("FAL_KEY="):
                        key = s.split("=", 1)[1].strip().strip('"').strip("'")
                        if key:
                            os.environ["FAL_KEY"] = key
                            return key
                    elif path.endswith(".fal_real") and s and "|" not in s:
                        os.environ["FAL_KEY"] = s
                        return s
        except OSError:
            continue
    return os.environ.get("FAL_KEY")


NO_TEXT = (
    "Absolutely no legible writing anywhere: no text, no words, no letters, no numbers, no digits, "
    "no serial plates, no labels, no decals, no signage, no brand marks, no company logos, no watermarks. "
    "Any control panel, gauge, screen or readout in the frame is switched off, blank or completely out of "
    "focus, so no symbols are readable. "
    "No illustration, no digital art, no abstract art, no 3D render, no CGI, no video-game look, "
    "no neon, no glowing lines, no light trails, no geometric patterns, no HUD graphics."
)

PHOTO = (
    "Real lens, real sensor: natural motion blur on moving workers, uneven dust and fingerprint smears "
    "on the metal, imperfect paint and tape, slightly crooked cables, clutter that no art director "
    "arranged, soft highlight rolloff, visible photographic grain, no computer-render smoothness, no "
    "plastic-looking surfaces, no impossibly clean geometry."
)

NO_DATACENTER = (
    "This is a factory, not a data centre: no long hallway, no corridor, no aisle lined with server "
    "racks, no cold-aisle blue lighting, no glass-walled machine room. The setting is an industrial "
    "electronics assembly plant with workbenches, conveyors, tooling and factory architecture."
)

PROMPTS = {
    # A — technician at the line, chassis going into a test rack
    "1": (
        "Professional editorial stock photograph, shot on a full-frame DSLR with an 85mm lens at f/2, "
        "of a technician in a pale anti-static smock and blue nitrile gloves on the assembly floor of a "
        "large electronics manufacturing plant, both hands guiding a brushed-steel 2U rack server chassis "
        "into a wheeled metal test rack on the production line. In the soft-focus background other "
        "workers in the same smocks tend open chassis trays along a long assembly bench under bright "
        "industrial high-bay lighting; coiled cabling, ESD mats, torque drivers and grey plastic bins of "
        "components are scattered on the bench in the foreground, a blurred conveyor rail crossing behind. "
        "Shallow depth of field with the technician's hands and the chassis edge tack-sharp, muted factory "
        "colour palette of grey steel, warm skin tones and sage-green smocks, honest scuffs and dust on "
        "the metal, mild sensor noise, subtle film grain, natural window light mixing with overhead "
        "fluorescent, no CGI sheen. Photorealistic, extremely high detail, candid photojournalism, "
        "16:9 landscape composition. " + NO_DATACENTER + " " + NO_TEXT
    ),
    # B — closer: hands + chassis on an overhead conveyor / workstation
    "2": (
        "Photo-realistic documentary photograph, 35mm lens at f/2.8, close over-the-shoulder view of a "
        "factory worker in a grey anti-static smock pressing a rack server chassis down onto an overhead "
        "assembly conveyor runner inside a busy electronics plant, the machine's painted steel frame and "
        "aluminium guide rails dominating the frame, a row of half-built servers receding out of focus "
        "along the line behind. Vivid industrial texture: powder-coated green machinery, scuffed metal, "
        "yellow floor markings blurred at the edge of frame, thick power cables and pneumatic hoses, dust "
        "motes in the air catching work-lamp light. Soft even factory illumination, gentle highlight "
        "rolloff, shallow depth of field, natural grain, realistic skin and fabric detail, no colour "
        "grading gimmicks. Photorealistic, high detail, editorial photojournalism, 16:9 landscape "
        "composition. " + NO_DATACENTER + " " + PHOTO + " " + NO_TEXT
    ),
    # C — wide establishing shot of the plant floor with a server line
    "3": (
        "Wide professional stock photograph of the interior of an electronics manufacturing facility: a "
        "production line of rack server assemblies running diagonally into the frame, technicians in "
        "light-blue smocks and hairnets spaced along the benches inspecting chassis with clipboards and "
        "test handsets, one worker in the near foreground crouched to check cabling at the rear of a "
        "rack, another lifting a chassis onto a low conveyor. High ceiling with exposed steel trusses, "
        "ductwork and rows of industrial pendant lights, epoxy floor with faded painted lines, pallets "
        "of cardboard-shrouded equipment stacked at the sides. Shot with a 24mm lens, deep but softly "
        "rendered space, slight atmospheric haze from the depth of the plant, cool daylight from high "
        "windows mixing with warm tungsten work lamps, natural muted colour, honest wear and clutter, "
        "mild film grain. Photorealistic, extremely high detail, editorial documentary photography, "
        "16:9 landscape composition. " + NO_DATACENTER + " " + PHOTO + " " + NO_TEXT
    ),
}


def main():
    if ATTEMPT not in PROMPTS:
        raise SystemExit(f"ERROR: ATTEMPT must be one of {sorted(PROMPTS)}")
    key = load_fal_key()
    if not key:
        raise SystemExit("ERROR: FAL_KEY not found")

    import fal_client

    args = {
        "prompt": PROMPTS[ATTEMPT],
        "image_size": "landscape_16_9",
        "num_inference_steps": 4,
        "num_images": 1,
        "enable_safety_checker": True,
    }
    print(f"SLUG={SLUG} ATTEMPT={ATTEMPT}")
    result = fal_client.subscribe("fal-ai/flux/schnell", arguments=args)

    image_url = None
    if isinstance(result, dict):
        imgs = result.get("images") or []
        if imgs:
            image_url = imgs[0].get("url")
    if not image_url:
        raise SystemExit(f"ERROR: no image URL in result: {str(result)[:300]}")
    print("Image URL:", image_url)

    r = requests.get(image_url, timeout=180)
    r.raise_for_status()

    tmp = f"/tmp/dell-backlog-hero-raw-{ATTEMPT}.jpg"
    with open(tmp, "wb") as f:
        f.write(r.content)

    img = Image.open(tmp).convert("RGB")
    # center-crop to 16:9, then resize to 1920x1080
    w, h = img.size
    target = 1920 / 1080
    if w / h > target:
        nw = int(h * target)
        img = img.crop(((w - nw) // 2, 0, (w + nw) // 2, h))
    else:
        nh = int(w / target)
        img = img.crop((0, (h - nh) // 2, w, (h + nh) // 2))
    img = img.resize((1920, 1080), Image.LANCZOS)

    os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
    for q in (92, 90, 88, 86, 84, 82, 80, 78, 76):
        img.save(OUTPUT, "JPEG", quality=q, optimize=True, progressive=True)
        size = os.path.getsize(OUTPUT)
        if size <= MAX_BYTES:
            break
    print(f"Saved: {OUTPUT} {img.size} q={q} bytes={size}")

    os.makedirs(os.path.dirname(BACKUP), exist_ok=True)
    img.save(BACKUP, "JPEG", quality=q, optimize=True, progressive=True)
    print(f"Backup: {BACKUP} bytes={os.path.getsize(BACKUP)}")


if __name__ == "__main__":
    main()
