#!/usr/bin/env python3
"""Generate hero for nbis-nvidia-gpu-hour-revenue-share-2026 (fal flux/schnell).

Subject: Nebius Group (NBIS) — an AI cloud that rents GPU compute by the hour.
Story: Nvidia's draft plan to keep ownership of servers shipped outside the US
and skim the first ~$5 of every GPU-hour, shrinking the neocloud margin to a
hosting spread. The cloud provider becomes a landlord who does not own the
building.

Scene must differ from the four previous NBIS heroes (snowbound Nordic campus at
dusk x2, macro of a liquid-cooled rack, mid-build data hall, container module on
a crane, night campus with transmission towers):
a CLOSE INTERIOR view inside a live GPU hall — a technician's forearms in blue
nitrile gloves sliding a heavy, plain dark GPU server sled onto rack rails, the
rails and neighbouring tall racks falling into shallow bokeh, cool blue hall
light with a warm amber accent from the aisle behind.

Rules:
- PHOTO-REALISTIC stock photograph ONLY. No digital art, no neon, no CGI look.
- TEXT-FREE: no letters/numbers/logos/markings on slides, racks, gloves, floor.
- No human faces (hands/forearms only).
- Generate 1440x810, finalize 1536x864 center-crop, JPEG under 400KB.
- Hard cap: at most 2 FAL generations (ATTEMPT 1..2).

Usage: ATTEMPT=1 /home/chino/video-venv/bin/python3 scripts/gen-nbis-gpu-hour-hero-20261219.py
"""
import os
import sys
import requests
from PIL import Image

SLUG = os.environ.get("SLUG", "nbis-nvidia-gpu-hour-revenue-share-2026")
ATTEMPT = os.environ.get("ATTEMPT", "1")
OUTPUT = f"/home/chino/thesignal/public/img/articles/{SLUG}.jpg"
BACKUP = f"/home/chino/thesignal/_backup_dist/img/articles/{SLUG}.jpg"
W, H = 1440, 810
FINAL_W, FINAL_H = 1536, 864
MAX_BYTES = 400 * 1024

NO_TEXT = (
    "Every surface is plain and unmarked: no text, no letters, no numbers, "
    "no labels, no silkscreen printing, no asset tags, no printed markings on "
    "the server sled, the rack rails, the gloves or the floor, no logos, no "
    "brand names, no part numbers, no signage, no screens, no watermark, "
    "no caption, no illustration, no digital art, no cartoon, no 3D render, "
    "no CGI, no neon, no glowing lines, no synthwave, no geometric patterns, "
    "no abstract art, no charts, no sci-fi."
)

PROMPTS = {
    # 1 — hands racking a plain GPU sled, shallow depth of field
    "1": (
        "Photo-realistic documentary stock photograph from inside a working "
        "GPU data hall, shot close and low at rack height with a 50mm lens at "
        "f2.2: two forearms in blue nitrile gloves enter the frame from the "
        "lower right, both hands gripping the plain matte black top edge of a "
        "heavy rack-mount GPU server sled as it slides onto steel rack rails "
        "at mid-height. The sled is a wide flat metal chassis, blank front, a "
        "plain perforated ventilation grille across its face, no display and "
        "nothing printed on it. Behind and above, tall matte black racks "
        "repeat down the aisle into soft bokeh, their perforated door panels "
        "unlabelled, cable bundles of grey fibre and black power cords "
        "dressed neatly along the side of the rack. Cool blue-white hall light "
        "falls from overhead, with a single warm amber glow leaking from the "
        "aisle a few rows back so the hands and the sled edge read warm "
        "against the cool racks. Fine brushed-steel micro-texture on the rails, "
        "subtle dust in the air, faint reflections on the matte floor grille "
        "below. No faces, no people visible beyond the forearms and hands. "
        "Palette of graphite black, cold steel blue, warm amber accent, skin "
        "tone and pale nitrile blue. Realistic micro-texture, fine sensor "
        "grain, unretouched natural colour, 16:9 landscape composition, "
        "documentary infrastructure realism. " + NO_TEXT
    ),
    # 2 — wider rack elevation, sled part-way out on its rails
    "2": (
        "Photo-realistic industrial stock photograph, three-quarter view along "
        "a narrow GPU hall aisle, a wide matte black server chassis pulled "
        "part-way out of a tall rack on its sliding rails so it projects "
        "toward the camera, its front face plain and blank with a single "
        "perforated vent grille and no markings. The empty bay behind it is a "
        "dark rectangle, and the neighbouring bay doors are perforated metal "
        "with nothing printed on them. A pair of blue nitrile-gloved hands is "
        "steadying the chassis at its near corner, arms mostly cropped out of "
        "frame at the lower left, no face visible. Racks recede down the aisle "
        "into soft focus under cool blue-white overhead light, with one warm "
        "amber pool of light far down the row. Grey fibre trunk cables and "
        "black power whips run in tidy vertical bundles beside the rack, a "
        "steel step stool at the frame edge. Slight angle, shallow depth of "
        "field on the chassis face, realistic scuffs on the chassis edges, "
        "fine sensor grain, unretouched natural colour. Palette of graphite "
        "black, cold steel blue, warm amber accent and pale nitrile blue. "
        "16:9 landscape composition, documentary infrastructure realism. "
        + NO_TEXT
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


def load_gemini_key():
    path = "/home/chino/video_output/.gemini_key"
    if os.path.exists(path):
        with open(path) as f:
            key = f.read().strip()
            if key:
                return key
    return os.environ.get("GEMINI_API_KEY")


GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-3-pro-image")


def generate_gemini(prompt, out_path):
    import base64
    import json as _json
    key = load_gemini_key()
    if not key:
        print("ERROR: Gemini key not found")
        sys.exit(1)
    print(f"Generating image with Gemini {GEMINI_MODEL}...")
    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        f"{GEMINI_MODEL}:generateContent"
    )
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "imageConfig": {"aspectRatio": "16:9"},
            "responseModalities": ["IMAGE"],
        },
    }
    r = requests.post(
        url,
        headers={"x-goog-api-key": key, "Content-Type": "application/json"},
        data=_json.dumps(payload),
        timeout=240,
    )
    r.raise_for_status()
    j = r.json()
    try:
        parts = j["candidates"][0]["content"]["parts"]
    except (KeyError, IndexError):
        print(f"ERROR: no parts in Gemini result: {_json.dumps(j)[:400]}")
        sys.exit(1)
    for p in parts:
        inline = p.get("inlineData") or p.get("inline_data")
        if inline and inline.get("data"):
            data = base64.b64decode(inline["data"])
            os.makedirs(os.path.dirname(out_path), exist_ok=True)
            with open(out_path, "wb") as f:
                f.write(data)
            img = Image.open(out_path)
            print(f"Downloaded: {out_path}  size={img.size}  bytes={len(data)}")
            return img
    print(f"ERROR: no image in Gemini result: {_json.dumps(j)[:400]}")
    sys.exit(1)


def generate(prompt, out_path):
    fal_ok = True
    try:
        import fal_client  # noqa: F401
        if not load_fal_key():
            fal_ok = False
            print("WARN: FAL_KEY not found — skipping FAL")
    except Exception as e:  # noqa: BLE001
        fal_ok = False
        print(f"WARN: FAL unavailable ({type(e).__name__}) — skipping FAL")
    if fal_ok:
        try:
            import fal_client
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
            if image_url:
                print(f"Image URL: {image_url}")
                r = requests.get(image_url, timeout=120)
                r.raise_for_status()
                os.makedirs(os.path.dirname(out_path), exist_ok=True)
                with open(out_path, "wb") as f:
                    f.write(r.content)
                img = Image.open(out_path)
                print(f"Downloaded: {out_path}  size={img.size}  bytes={len(r.content)}")
                return img
            print(f"WARN: no image URL in FAL result: {result}")
        except Exception as e:  # noqa: BLE001
            print(f"WARN: FAL generation failed ({type(e).__name__}): {str(e)[:200]}")
    print("Falling back to Gemini image generation...")
    return generate_gemini(prompt, out_path)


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
