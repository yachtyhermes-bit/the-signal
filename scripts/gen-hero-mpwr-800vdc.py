#!/usr/bin/env python3
"""Generate the hero for mpwr-800vdc-ai-power-architecture-2026.

Subject: high-voltage DC power conversion hardware — copper busbars, finned
heat sinks, power shelves. Deliberately NOT a data-center hallway / server aisle.

Usage: ATTEMPT=1|2|3 python3 scripts/gen-hero-mpwr-800vdc.py
"""
import os
import sys
import requests
from PIL import Image

SLUG = "mpwr-800vdc-ai-power-architecture-2026"
ATTEMPT = os.environ.get("ATTEMPT", "1")
OUTPUT = f"/home/chino/thesignal/public/img/articles/{SLUG}.jpg"
GEN_W, GEN_H = 1440, 810
FINAL_W, FINAL_H = 1536, 864

NO_TEXT = (
    "Completely plain unmarked metal and plastic surfaces: no text, no letters, "
    "no numbers, no serial numbers, no labels, no nameplates, no decals, no "
    "stencils, no warning stickers, no brand names, no logos, no stickers of any "
    "kind, no screens, no monitors, no readouts, no watermark, no illustration, "
    "no digital art, no CGI render, no neon, no glowing lines, no geometric "
    "patterns, no abstract art."
)

STYLE = (
    "Ultra-realistic professional stock photograph, full-frame DSLR, 50mm lens at "
    "f/2.0, shallow depth of field, natural industrial lighting, fine surface "
    "detail, muted realistic color, 16:9 landscape composition. "
)

PROMPTS = {
    # Close, shallow-DOF inspection of a high-voltage DC distribution cabinet.
    "1": (
        "Ultra-realistic close-up photograph inside an industrial high-voltage DC "
        "power distribution cabinet: two thick rectangular copper busbars bolted "
        "to insulators, stacked laminated copper flex bars, large finned aluminum "
        "heat sinks, heavy black insulated cable lugs and matte grey metalwork, "
        "one deep row of identical power conversion modules receding into soft "
        "focus behind it, faint dust and machined metal grain, cool daylight from "
        "the left and a warm work-lamp glow from the right, shallow focus on the "
        "nearest copper busbar joint, 16:9 landscape composition. " + NO_TEXT
    ),
    # Macro bench shot: laminated copper busbar joint + heat sink, no racks at all.
    "2": (
        "Ultra-realistic macro photograph on a matte steel engineering workbench: a "
        "heavy laminated copper busbar stack bolted with large stainless hex bolts "
        "and thick washers, a second copper bar angling away out of focus, one "
        "tall finned aluminum heat sink standing behind it, insulated black cable "
        "lugs and a coil of heavy gauge wire beside, scattered fine metal "
        "swarf and fingerprints on the copper, softly blurred instrument bench "
        "and tool tray in the deep background, warm directional workshop light "
        "raking across the copper grain, extremely shallow depth of field, 16:9 "
        "landscape composition. This is a bench close-up of power-electronics "
        "hardware, not a server room: no server racks, no rack aisle, no "
        "computer room, no hallway. " + NO_TEXT
    ),
    # 3/4 view of an open DC power shelf on a bench — clearly "power shelf", no aisle.
    "3": (
        "Ultra-realistic photograph of an open high-voltage DC power conversion "
        "shelf lying on a clean grey workbench, shot at a three-quarter angle from "
        "just above: three identical rectifier modules seated in their bays, each "
        "capped with a plain finned aluminum heat sink, a thick copper busbar "
        "running along the front edge with bolted lugs and insulated cable tails "
        "hanging clear, bare steel chassis rails and a few torx screws on the "
        "bench, softly blurred workshop tools and a concrete wall in the far "
        "background, warm overhead work light with soft shadows, shallow depth of "
        "field on the front busbar, 16:9 landscape composition. This is a single "
        "power shelf on a workbench, not a computer room: no server racks, no rack "
        "aisle, no data-center hallway. " + NO_TEXT
    ),
}


def load_fal_key():
    for path, prefix in (
        ("/home/chino/hermes-workspace/studio-api/.env", "FAL_KEY="),
    ):
        if os.path.exists(path):
            with open(path) as f:
                for line in f:
                    if line.startswith(prefix):
                        key = line.split("=", 1)[1].strip().strip('"').strip("'")
                        os.environ["FAL_KEY"] = key
                        return key
    return os.environ.get("FAL_KEY")


def generate(prompt, out_path):
    import fal_client

    if not load_fal_key():
        print("ERROR: FAL_KEY not found")
        sys.exit(1)
    print(f"Generating with fal flux/schnell (attempt {ATTEMPT})...")
    result = fal_client.subscribe(
        "fal-ai/flux/schnell",
        arguments={
            "prompt": prompt,
            "image_size": {"width": GEN_W, "height": GEN_H},
            "num_inference_steps": 4,
            "enable_safety_checker": False,
        },
    )
    image_url = (result.get("images") or [{}])[0].get("url") or result.get("output")
    if not image_url:
        print(f"ERROR: no image url in {result}")
        sys.exit(1)
    r = requests.get(image_url, timeout=120)
    r.raise_for_status()
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "wb") as f:
        f.write(r.content)
    img = Image.open(out_path)
    print(f"Downloaded {out_path} size={img.size} bytes={len(r.content)}")
    return img


def fit_16x9(img):
    w, h = img.size
    target = FINAL_W / FINAL_H
    cur = w / h
    if cur > target:
        new_w = int(h * target)
        left = (w - new_w) // 2
        img = img.crop((left, 0, left + new_w, h))
    elif cur < target:
        new_h = int(w / target)
        top = (h - new_h) // 2
        img = img.crop((0, top, w, top + new_h))
    return img.resize((FINAL_W, FINAL_H), Image.LANCZOS)


def main():
    prompt = PROMPTS[ATTEMPT]
    img = generate(prompt, OUTPUT)
    img = fit_16x9(img).convert("RGB")
    for q in (90, 84, 78, 72):
        img.save(OUTPUT, "JPEG", quality=q, optimize=True, progressive=True)
        size = os.path.getsize(OUTPUT)
        if size < 400_000:
            break
    print(f"Saved {OUTPUT} dims={img.size} bytes={os.path.getsize(OUTPUT)} q={q}")
    print("PROMPT_USED>>>" + prompt)


if __name__ == "__main__":
    main()
