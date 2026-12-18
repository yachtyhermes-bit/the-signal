#!/usr/bin/env python3
"""Hero for stock-based-compensation-dilution-explainer-2026.

Scene: modern open-plan software company office in daylight — employees at
desks and monitors, warm natural light through large windows, shallow depth
of field, editorial stock-photo feel. Real workplace, not a finance abstraction.

Usage: ATTEMPT=1 /home/chino/video-venv/bin/python3 scripts/gen-stock-based-compensation-dilution-hero-20261123.py
"""
import os
import sys
import requests
from PIL import Image

SLUG = os.environ.get("SLUG", "stock-based-compensation-dilution-explainer-2026")
ATTEMPT = os.environ.get("ATTEMPT", "1")
MODEL = os.environ.get("MODEL", "fal-ai/flux/dev")
OUTPUT = f"/home/chino/thesignal/public/img/articles/{SLUG}.jpg"
BACKUP = f"/home/chino/thesignal/_backup_dist/img/articles/{SLUG}.jpg"
W, H = 1440, 810
FINAL_W, FINAL_H = 1536, 864
MAX_BYTES = 400 * 1024

NO_TEXT = (
    "No text anywhere: no letters, no numbers, no words, no writing, no "
    "labels, no signage, no logos, no brand names, no watermarks, no captions, "
    "no overlay graphics, no charts, no graphs, no diagrams, no icons, no "
    "user-interface elements. All computer screens are turned away, dimmed or "
    "rendered as soft out-of-focus glow with no legible content. "
    "Not a data center, not a server room, not a server aisle, not a long "
    "hallway of racks, no server racks, no networking switches, no cable "
    "trays. No abstract art, no digital art, no illustration, no 3D render, "
    "no CGI, no neon, no synthwave, no glowing lines, no geometric patterns, "
    "no sci-fi look."
)

PROMPTS = {
    # 1 — wide editorial view of an open-plan software office, side/back angles
    "1": (
        "Photo-realistic professional editorial stock photograph of a modern "
        "open-plan software company office during a normal working day. Wide "
        "view from a slightly elevated standing position, looking diagonally "
        "across the room. In the sharp middle distance a young woman in a "
        "soft grey knit sweater sits at a light oak desk seen from the side "
        "and slightly behind, leaning toward a large monitor, one hand on a "
        "keyboard, a notebook and a ceramic mug beside her, her face in "
        "three-quarter profile and partly turned away. Two desks further on, "
        "a man in a dark blue shirt sits facing away from the camera at his "
        "own monitor, and beyond him a third colleague in a light shirt "
        "stands talking with a fourth person beside a desk, both softly out "
        "of focus. Desks are pale oak on slim black legs in an irregular row, "
        "each with a large thin-bezel monitor, a laptop, small plants in "
        "concrete pots, scattered papers with no legible content, and mugs. "
        "The room has a high exposed concrete ceiling with linear pendant "
        "lights, white walls, a few tall green plants, and an acoustic felt "
        "panel wall in oatmeal grey at the right. Along the left side, a "
        "continuous run of floor-to-ceiling windows lets in warm low-angle "
        "afternoon daylight that rakes across the desks, casting long soft "
        "shadows and a gentle golden haze in the air, with green tree "
        "canopy blurred outside. Cool daylight fill from the windows against "
        "warm interior bounce light, natural skin tones, realistic fabric "
        "and wood texture, fine sensor grain, unretouched documentary color, "
        "no studio lighting. Shot on a full-frame camera with a 35mm lens at "
        "f2.0, shallow depth of field with the near desk edge and far "
        "background falling softly out of focus, eye-level-to-slightly-high "
        "camera, 16:9 landscape composition. " + NO_TEXT
    ),
    # 2 — over-the-shoulder from behind a row of desks toward the windows
    "2": (
        "Photo-realistic professional editorial stock photograph, camera "
        "positioned behind and between two rows of desks in a modern "
        "open-plan software office, looking toward a wall of large windows "
        "with warm afternoon sun. In the foreground, close and softly out of "
        "focus, the back of a man's shoulder in a charcoal grey t-shirt and "
        "the corner of an oak desk with a laptop. In the sharp middle "
        "distance a woman with dark hair tied back sits at her desk in a "
        "cream cardigan, seen from behind and slightly to the left, typing at "
        "a large monitor whose screen faces away from the camera, another "
        "colleague in a rust-orange sweater working two desks over, and a "
        "third person standing near the windows in conversation, all "
        "natural and unposed. Pale oak desks, black task chairs, small "
        "potted plants, white ceramic mugs, notebooks with no legible "
        "writing, and a low felt room divider in muted sage. Exposed "
        "concrete ceiling with slim black pendant lights, polished concrete "
        "floor with soft reflections of the window light, warm sunlight "
        "flaring gently at the window edges with tree foliage blurred "
        "outside, dust motes in the light, cool shadow fill in the room. "
        "Realistic skin, hair and fabric texture, fine sensor grain, "
        "unretouched natural color, shallow depth of field. Shot on a "
        "full-frame camera with a 50mm lens at f1.8, 16:9 landscape "
        "composition. " + NO_TEXT
    ),
    # 3 — human-scale three-quarter view of a small team cluster near desks
    "3": (
        "Photo-realistic professional editorial stock photograph of a small "
        "software team working together in a bright modern open-plan office. "
        "Three-quarter view at seated eye level: a woman in a navy blouse and "
        "a man in a light grey henley sit side by side at an oak desk, both "
        "seen from the side and slightly behind, leaning toward one large "
        "monitor whose back faces the camera, the woman pointing at the "
        "screen while the man rests his chin on one hand; a third colleague "
        "in a mustard-yellow sweater leans over the desk from the far side, "
        "her face turned away toward the screen. Natural relaxed body "
        "language, ordinary work clothes, no eye contact with the camera. "
        "The desk holds a laptop, two mugs, a stack of sticky notes with no "
        "writing, a small trailing plant. Behind them the open office "
        "continues into soft bokeh with more desks, black chairs and "
        "colleagues, a large window wall on the right throwing warm golden "
        "afternoon light across the group with gentle lens flare, cool "
        "shade on their near side, exposed concrete ceiling and felt "
        "acoustic panels above. Realistic skin, hair and knitwear texture, "
        "fine sensor grain, unretouched documentary color, shallow depth of "
        "field with the three people crisp and the background melting away. "
        "Shot on a full-frame camera with an 85mm lens at f2.0, 16:9 "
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
    print(f"Generating with {MODEL} ...")
    args = {
        "prompt": prompt,
        "image_size": {"width": W, "height": H},
        "num_inference_steps": 28,
        "guidance_scale": 3.5,
        "enable_safety_checker": False,
    }
    result = fal_client.subscribe(MODEL, arguments=args)
    image_url = None
    if "images" in result and len(result["images"]) > 0:
        image_url = result["images"][0]["url"]
    elif "output" in result:
        image_url = result["output"]
    elif "image" in result:
        image_url = result["image"]
    if not image_url:
        print(f"ERROR: no image URL in result: {result}")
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
