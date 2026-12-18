#!/usr/bin/env python3
"""Generate hero for arm-royalty-model-ai-capex-test-2026 (fal flux/schnell).

Subject: Arm Holdings (ARM) — the chip-design IP company that licenses CPU
cores and collects a per-chip royalty. Angle is analytical: a 97%-gross-margin
royalty business being repriced by the AI-infrastructure selloff, stock roughly
halved from its June peak.

MANDATORY SCENE FAMILY: a chip-DESIGN environment — a bright modern
semiconductor design studio / EDA lab. NOT a fab floor (no bunny suits, no
lithography tools), NOT a data center (no server aisles, no racks), NOT a
wafer-fab cleanroom.

Rules:
- PHOTO-REALISTIC stock photograph ONLY. Warm-neutral tones, professional
  lighting, shallow depth of field.
- TEXT-FREE: no legible text, UI strings, filenames, numbers, labels, logos,
  brand names or watermarks anywhere — screens show only abstract block-level
  floorplan shapes with no readable glyphs.
- Generate 1440x810, finalize 1536x864, hard cap 400KB.
- Hard cap: at most 3 FAL generations (ATTEMPT 1..3).

Usage: ATTEMPT=1 /home/chino/video-venv/bin/python3 \
  scripts/gen-arm-royalty-model-ai-capex-test-hero-20261101.py
"""
import os
import sys
import requests
from PIL import Image

SLUG = os.environ.get("SLUG", "arm-royalty-model-ai-capex-test-2026")
ATTEMPT = os.environ.get("ATTEMPT", "1")
OUTPUT = f"/home/chino/thesignal/public/img/articles/{SLUG}.jpg"
BACKUP = f"/home/chino/thesignal/_backup_dist/img/articles/{SLUG}.jpg"
W, H = 1440, 810  # 16:9 generation size
FINAL_W, FINAL_H = 1536, 864
MAX_BYTES = 400 * 1024

NO_TEXT = (
    "Every surface in the frame is plain and unmarked. The image contains no "
    "readable text anywhere: no letters, no words, no numbers, no digits, no "
    "code, no filenames, no menus, no toolbars, no icons, no cursor labels, no "
    "UI strings, no dialog boxes, no charts with axis labels, no signage, no "
    "whiteboard writing, no sticky notes with writing, no labels, no "
    "silkscreen printing, no logos, no brand names, no company names, no "
    "trademarks, no manufacturer badges on bezels or rear housings, no "
    "watermark, no caption, no signature. No screen in the frame shows any "
    "content, any interface, any diagram or any character of any script: "
    "where a display appears it faces away, is switched off, or carries only "
    "an even featureless glow. No illustration, no digital art, no "
    "cartoon, no 3D render, no CGI, no neon, no glowing laser lines, no "
    "synthwave, no futuristic HUD overlays, no holograms, no augmented "
    "reality graphics, no server racks, no server aisle, no data center "
    "hallway, no cleanroom bunny suit, no lithography machine."
)

PROMPTS = {
    # 1 — bright design studio, two engineers at large monitors with floorplans
    "1": (
        "Photo-realistic professional editorial stock photograph of a bright, "
        "modern semiconductor design studio, shot on a full-frame camera with "
        "an 85mm lens at f/2.0. In the mid-ground, two engineers sit side by "
        "side at a long pale oak desk, seen from a three-quarter rear angle so "
        "their faces are turned away and mostly out of focus: one in a soft "
        "grey knit sweater with sleeves pushed up, the other in a plain dark "
        "shirt, both leaning slightly toward their screens, one hand resting "
        "near a keyboard. In front of them, two large matte-black monitors are "
        "angled toward the camera, their screens filled with an abstract "
        "block-level chip floorplan: clusters of soft rectangular regions in "
        "muted slate blue, pale teal and warm grey arranged in a dense grid, "
        "fine lighter trace lines linking the blocks, the whole diagram gently "
        "blown out and slightly soft so nothing on it resolves into lettering. "
        "A slim silver laptop sits open at the left edge of the desk, its "
        "screen showing only a plain grey field. The studio behind them is "
        "airy and uncluttered: tall windows on the left spilling soft cool "
        "daylight across the desk, a white wall, a low shelf with a few "
        "out-of-focus binders, a small potted plant, warm-neutral paint and "
        "pale wood tones. Warm neutral colour grade with a gentle amber cast "
        "in the highlights and honest shadow detail. Very shallow depth of "
        "field: the nearest monitor bezel and the engineers' shoulders are "
        "sharp, the background melts into creamy bokeh, real optical blur, "
        "natural fine sensor grain, subtle vignette, slightly imperfect "
        "handheld framing, no plastic sheen, no perfect symmetry. "
        "16:9 landscape composition. " + NO_TEXT
    ),
    # 2 — macro: silicon wafer on a design desk, monitors turned away, no screen content
    "2": (
        "Photo-realistic professional stock photograph, macro, shot at a low "
        "three-quarter angle across a bright semiconductor design studio desk. "
        "In tack-sharp focus in the foreground: a bare silicon wafer lying "
        "flat on a matte warm-grey desk pad — a 300mm disc of mirror-polished "
        "silicon whose surface is a precise mosaic of hundreds of identical "
        "rectangular die, the polished face catching a soft iridescent sheen "
        "of pale violet, gold and faint green from the window, a few "
        "fingertip smudges and a fine speck of dust near the edge. A "
        "designer's hand in a plain dark sleeve enters from the right, "
        "holding the wafer's rim between thumb and forefinger, only the "
        "fingers and the cuff visible and softly out of focus. Beside the "
        "wafer lie a black anodised aluminium wafer carrier, a slim silver "
        "pen, and a small stack of plain white printouts — every sheet turned "
        "blank side up or showing only faint uniform grey line-work with no "
        "annotations. Behind the desk, two large monitors stand turned "
        "steeply away from the camera so their screens face the far wall: "
        "only their dark rear housings, matte bezel edges and a thin spill of "
        "cool blue-grey light along the desktop are visible. The studio is "
        "bright and quiet: a tall window at the upper left, a pale plaster "
        "wall, a blurred shelf of grey binders, warm oak desk edge. Warm "
        "neutral daylight, soft directional shadows, gentle amber bounce on "
        "the desk, cool specular highlights on the wafer. Shot on a full-frame "
        "camera with a 100mm macro lens at f/2.8, extremely shallow depth of "
        "field — the near half of the wafer and the desk pad tack sharp, "
        "everything behind dissolving into smooth creamy bokeh, real optical "
        "blur, natural fine sensor grain, honest exposure, subtle vignette, "
        "slightly imperfect handheld framing. 16:9 landscape composition. "
        + NO_TEXT
    ),
    # 3 — wide: open-plan design studio from behind, monitors face away
    "3": (
        "Photo-realistic professional editorial stock photograph of a bright, "
        "open-plan semiconductor design studio, wide shot from a slightly "
        "elevated angle behind a row of workstations. Four designers sit at "
        "long pale-oak desks facing away from the camera toward screens "
        "mounted on a low white partition wall — seen from behind, only their "
        "shoulders, the backs of their heads and the shapes of their chairs "
        "are visible, in plain knit sweaters and dark shirts, one with a "
        "hand raised toward a keyboard. Every monitor faces the far wall and "
        "away from the lens: what the viewer sees is their slim dark rear "
        "housings, the soft cool spill of their glow along the desktop edge, "
        "and the pale blue light they cast onto the partition — no screen "
        "content is visible at all. The desks carry a neat working scatter: "
        "mechanical keyboards with blank keycaps, a trackball, blank white "
        "paper pads with no writing, grey pens, a slim closed laptop, a "
        "ceramic cup with no marking, and a small model of a circuit board "
        "resting on a stand. The studio around them is warm and human: a "
        "white plaster ceiling with recessed diffused lights, tall windows "
        "along the right wall pouring in soft late-afternoon daylight, "
        "warm oak floors, a glass partition on the left with the blurred "
        "shapes of the next room behind it, two potted plants, a low shelf "
        "of grey binders turned spine-in. Warm neutral colour grade, "
        "professional interior lighting, gentle amber highlights and clean "
        "shadow detail. Shot on a full-frame camera with a 50mm lens at "
        "f/2.0, shallow depth of field with the middle row of desks and "
        "monitors in focus and the foreground and far wall softly blurred, "
        "real optical defocus, natural fine sensor grain, honest contrast, "
        "subtle vignette, calm documentary realism, no CGI gloss, no "
        "symmetry. 16:9 landscape composition. " + NO_TEXT
    ),
    # 4 — straight-down overhead of a design engineer's desk, no hands
    "4": (
        "Photo-realistic professional editorial stock photograph shot straight "
        "down from overhead onto a semiconductor design engineer's desk, "
        "top-down flat lay, lit by soft diffuse daylight from a window at the "
        "left. The desk surface is a warm light oak veneer with a faint satin "
        "sheen and a few honest scuff marks. Arranged across it: a bare "
        "silicon wafer lying flat in the left third, its mirror-polished face "
        "a precise repetition of hundreds of small rectangular die, throwing "
        "a soft iridescent haze of pale gold, violet and green; a second, "
        "smaller wafer fragment resting on a matte black carrier tray with a "
        "machined aluminium rim; a slim silver mechanical pencil and a grey "
        "staedtler-style eraser, plain and unbranded; a blank white A4 pad "
        "with faint blue rules and nothing written on it; a black anodised "
        "calibration block; a small spool of fine copper wire; a ceramic "
        "coffee cup with an unmarked matte white glaze, a thin wisp of steam "
        "rising and catching the light; and at the top edge of the frame a "
        "laptop seen from behind, its lid closed, matte aluminium. A grey "
        "antistatic mat covers the right third of the desk, its surface a "
        "fine even texture. Soft directional daylight rakes from the upper "
        "left, casting long gentle shadows of the cup and the wafer carrier "
        "across the oak, with clean warm-neutral tones and no harsh "
        "highlights. Shot on a full-frame camera with a 40mm lens from "
        "directly above at f/4, natural perspective, everything in the "
        "centre sharp and the corners falling off very slightly, realistic "
        "material texture on wood, metal, silicon and ceramic, fine film "
        "grain, unretouched colour, slightly uneven ambient exposure as if "
        "lit by one window, gentle vignette. Real photograph, not a render: "
        "visible dust motes, a stray fibre on the mat, a faint fingerprint "
        "on the wafer edge. 16:9 landscape composition. " + NO_TEXT
    ),
}


def load_fal_key():
    env_path = "/home/chino/hermes-workspace/studio-api/.env"
    if os.path.exists(env_path):
        with open(env_path) as f:
            for line in f:
                if line.startswith("FAL_KEY="):
                    key = line.split("=", 1)[1].strip().strip('"').strip("'")
                    if key:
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
    result = fal_client.subscribe(
        "fal-ai/flux/schnell",
        arguments={
            "prompt": prompt,
            "image_size": {"width": W, "height": H},
            "num_inference_steps": 4,
            "enable_safety_checker": False,
        },
    )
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


def crop_to_ratio(img):
    """Center-crop to 16:9 then resize to 1536x864."""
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


def save_under_cap(img, path):
    """Save JPEG, stepping quality down until under MAX_BYTES."""
    for q in (92, 90, 88, 86, 84, 82, 80, 78, 76, 74):
        img.save(path, "JPEG", quality=q, optimize=True, progressive=True)
        size = os.path.getsize(path)
        print(f"  q={q} -> {size} bytes")
        if size < MAX_BYTES:
            return size
    return os.path.getsize(path)


def main():
    if ATTEMPT not in PROMPTS:
        print(f"ERROR: no prompt for ATTEMPT={ATTEMPT}")
        sys.exit(1)
    prompt = PROMPTS[ATTEMPT]
    print(f"SLUG={SLUG} ATTEMPT={ATTEMPT}")
    img = generate(prompt, OUTPUT)
    img = crop_to_ratio(img)
    size = save_under_cap(img, OUTPUT)
    print(f"Saved final hero: {OUTPUT}  dimensions={img.size}  bytes={size}")
    os.makedirs(os.path.dirname(BACKUP), exist_ok=True)
    img.save(BACKUP, "JPEG", quality=90, optimize=True, progressive=True)
    print(f"Mirrored to {BACKUP}  bytes={os.path.getsize(BACKUP)}")


if __name__ == "__main__":
    main()
