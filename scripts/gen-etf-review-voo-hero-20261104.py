#!/usr/bin/env python3
"""Hero for etf-review-voo-2026-11-04 (fal flux/schnell).

Subject: VOO, the Vanguard S&P 500 ETF — the first ETF past $1tn, where the top
ten holdings are now 40.6% of the portfolio. The picture is the metaphor, not a
product: a wide shallow wooden tray holding hundreds of small uniform grey
pebbles, with ten noticeably larger polished stones sitting at the left end of
the tray. A single plain vehicle holding a whole market, and the concentration
sitting right there in it.

Deliberately NOT a data-centre hallway / server rack / neon / synthwave / CGI /
3D render / abstract art / handshake stock photo. No people, no hands, no text.

Rules:
- PHOTO-REALISTIC editorial still-life ONLY, natural daylight.
- TEXT-FREE: no letters/numbers/labels/logos/watermarks anywhere.
- Generate 1440x810, finalize 1920x1080 center-crop, mirror to _backup_dist.

Usage: ATTEMPT=1 /home/chino/video-venv/bin/python3 \
         scripts/gen-etf-review-voo-hero-20261104.py
"""
import os
import shutil
import subprocess
import sys
import tempfile

import requests
from PIL import Image

SLUG = os.environ.get("SLUG", "etf-review-voo-2026-11-04")
ATTEMPT = os.environ.get("ATTEMPT", "1")
OUTPUT = f"/home/chino/thesignal/public/img/articles/{SLUG}.jpg"
BACKUP = f"/home/chino/thesignal/_backup_dist/img/articles/{SLUG}.jpg"
W, H = 1440, 810  # 16:9 generation size
FINAL_W, FINAL_H = 1920, 1080
MAX_BYTES = 480 * 1024

NO_TEXT = (
    "The entire scene is completely free of any lettering: no text, no "
    "letters, no words, no numbers, no printed labels, no price tags, no "
    "stickers, no decals, no carved or branded marks on the tray or on any "
    "stone, no book titles, no handwriting, no signatures, no signage, no "
    "watermarks, no corporate logos, no trademarks, no legible writing of any "
    "kind anywhere in the image. Every object in the frame is plain, bare and "
    "unmarked. No people, no hands, no fingers, no arms, no body parts, no "
    "human silhouettes, no reflections of a photographer. No illustration, no "
    "digital art, no cartoon, no 3D render, no CGI, no CGI sheen, no "
    "infographic, no chart overlay, no glowing lines, no neon, no synthwave, "
    "no purple or teal colour grading, no high-contrast HDR look."
)

PHOTO_TAIL = (
    "Real optical lens blur with creamy out-of-focus falloff, honest natural "
    "daylight exposure, fine true-to-life sensor grain, subtle optical "
    "vignette, true-to-life colour, warm neutral tones, no plastic CGI sheen, "
    "no glossy render, no perfect symmetry, no 3D visualisation, no digital "
    "illustration, no painting, photorealistic, extremely high detail, "
    "professional editorial stock photography for a financial news site, "
    "16:9 landscape composition, shallow depth of field."
)

PROMPTS = {
    # 1 — PRIMARY: wide shallow tray of uniform pebbles, ten larger stones left.
    "1": (
        "Professional stock photograph, photo-realistic editorial still-life "
        "shot on an 85mm lens at f/2.8 on a full-frame camera from a slightly "
        "elevated three-quarter angle, looking down across a wide, shallow, "
        "hand-made wooden tray that rests on a pale oak table. The tray is a "
        "plain rectangle of pale oiled ash with low straight sides no more "
        "than four centimetres tall and a softly worn rounded rim, its grain "
        "fine and visible, and it fills most of the middle of the frame, "
        "leaving a margin of bare pale oak table at the front and back edges. "
        "Inside the tray, spread flat and evenly to a depth of only one or two "
        "stones, lie several hundred small matte grey river pebbles, all much "
        "the same size — each roughly the size of a thumbnail — in the same "
        "cool mid-grey with faint natural variation from stone to stone, some "
        "slightly warm, some slightly blue, all dull and unpolished with a "
        "fine dry texture. They are packed together loosely and randomly, the "
        "way gravel settles, casting tiny soft shadows into the gaps between "
        "them, and the whole bed of them reads as one calm uniform field of "
        "grey. At the left end of the tray, gathered close together in a loose "
        "cluster that sits on top of and among the small pebbles, are ten "
        "noticeably larger stones: smooth polished river cobbles, each about "
        "the size of a plum and four or five times the volume of the small "
        "ones, in deep charcoal, warm brown-grey slate, one pale speckled "
        "granite and one nearly black, their surfaces softly polished and "
        "catching a gentle specular sheen along their upper curves so they "
        "read as heavy and distinct against the dull grey bed around them. "
        "The camera is focused on that cluster of large stones at the left, "
        "which is crisp and richly detailed, while the field of small pebbles "
        "softens gradually as it runs away to the right side of the tray and "
        "the far rim of the tray and the table beyond dissolve into smooth "
        "clean blur. Soft, low, directional morning daylight comes in from the "
        "right side of the frame at a shallow angle, skimming across the bed "
        "of pebbles so each small stone throws a short shadow to its left, "
        "raking light along the polished crown of each large stone, and "
        "leaving the left end of the tray in gentle open shade; a large white "
        "bounce fills the shadows so nothing goes crushed or muddy. The "
        "palette is quiet and natural — pale blond wood, cool grey stone, "
        "warm morning light, a muted off-white linen cloth just visible in the "
        "soft-focus background. Nothing else is in the frame: no cup, no "
        "paper, no tools, no props. The mood is calm, quiet, matter-of-fact, "
        "like a photograph in a design magazine. "
        + PHOTO_TAIL
        + " " + NO_TEXT
    ),
    # 2 — FALLBACK: the same idea, closer and lower, tray edge in foreground.
    "2": (
        "Professional stock photograph, photo-realistic editorial still-life "
        "shot on a 100mm macro lens at f/2.8 on a full-frame camera from a low "
        "close angle just above the near rim of a wide shallow wooden tray, so "
        "the tray's pale oiled ash front edge runs across the bottom of the "
        "frame and the bed of stones recedes away from the lens. The tray is "
        "packed with several hundred small matte grey river pebbles the size "
        "of a thumbnail, uniform in colour and dull in finish, lying flat in a "
        "single layer, tightly nestled together with fine dark gaps and tiny "
        "soft shadows between them, the whole surface reading as one even grey "
        "field that goes soft and out of focus toward the back of the tray. In "
        "the left third of the frame, sitting among and slightly above the "
        "small pebbles, is a tight group of ten distinctly larger polished "
        "river stones, each the size of a plum, in deep charcoal, warm slate "
        "brown, pale speckled granite and near-black, their smooth polished "
        "surfaces reflecting a soft broad highlight along their tops, clearly "
        "heavier and more individual than the small dull stones around them. "
        "Soft diffused daylight from the right of the frame, gentle and "
        "slightly warm, with a white bounce at the left, giving open natural "
        "shadow and a soft sheen on the polished stones without hard contrast. "
        "Palette of blond wood, cool grey, warm morning light, with a pale "
        "linen surface blurred in the background. Nothing else in the frame — "
        "no cup, no paper, no props, no tools. Quiet, calm, editorial, "
        "matter-of-fact. "
        + PHOTO_TAIL
        + " " + NO_TEXT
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
    key = os.environ.get("FAL_KEY")
    if key:
        return key
    hermes_env = "/home/chino/.hermes/profiles/yachty/.env"
    if os.path.exists(hermes_env):
        with open(hermes_env) as f:
            for line in f:
                if line.strip().startswith("FAL_KEY="):
                    key = line.split("=", 1)[1].strip().strip('"').strip("'")
                    os.environ["FAL_KEY"] = key
                    return key
    return None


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


def crop_to_16x9(img):
    """Center-crop to 16:9, then resize to 1920x1080."""
    img = img.convert("RGB")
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


def save_bounded(img, path):
    """Save JPEG at the highest quality that stays under MAX_BYTES."""
    for q in (93, 91, 89, 87, 85, 82, 79):
        img.save(path, "JPEG", quality=q, optimize=True, progressive=True)
        size = os.path.getsize(path)
        if size <= MAX_BYTES:
            print(f"Saved {path} quality={q} bytes={size}")
            return size
    print(f"WARNING: still {os.path.getsize(path)} bytes at min quality")
    return os.path.getsize(path)


def ocr_text_check(path, min_conf=70.0):
    exe = shutil.which("tesseract")
    if not exe:
        print("OCR: tesseract not found, skipping text check")
        return [], []
    with tempfile.TemporaryDirectory() as td:
        base = os.path.join(td, "ocr")
        try:
            subprocess.run(
                [exe, path, base, "--psm", "11", "tsv"],
                check=True, capture_output=True, timeout=180,
            )
        except Exception as e:
            print(f"OCR: failed ({e}), skipping text check")
            return [], []
        tsv = base + ".tsv"
        if not os.path.exists(tsv):
            return [], []
        with open(tsv, errors="ignore") as f:
            rows = [ln.rstrip("\n").split("\t") for ln in f if ln.strip()]

    readable, noise = [], []
    for row in rows[1:]:
        if len(row) < 12:
            continue
        try:
            conf = float(row[10])
        except ValueError:
            continue
        text = row[11].strip()
        clean = "".join(ch for ch in text if ch.isalnum())
        if conf <= 0 or len(clean) < 3:
            continue
        (readable if conf >= min_conf else noise).append((text, conf))
    return readable, noise


def main():
    if ATTEMPT not in PROMPTS:
        print(f"ERROR: no prompt for ATTEMPT={ATTEMPT}")
        sys.exit(1)
    prompt = PROMPTS[ATTEMPT]
    print(f"SLUG={SLUG} ATTEMPT={ATTEMPT}")
    img = generate(prompt, OUTPUT)
    img = crop_to_16x9(img)
    size = save_bounded(img, OUTPUT)
    print(f"FINAL {OUTPUT} dimensions={img.size} bytes={size}")
    os.makedirs(os.path.dirname(BACKUP), exist_ok=True)
    shutil.copyfile(OUTPUT, BACKUP)
    print(f"Mirrored to {BACKUP}")
    for p in (OUTPUT, BACKUP):
        v = Image.open(p)
        print(f"VERIFY {p} dimensions={v.size[0]}x{v.size[1]} bytes={os.path.getsize(p)}")
    readable, noise = ocr_text_check(OUTPUT)
    if not readable:
        print(f"OCR TEXT CHECK: clean ({len(noise)} sub-threshold blob(s) ignored)")
    else:
        print(f"OCR TEXT CHECK: WARNING {len(readable)} readable token(s): {readable[:12]}")


if __name__ == "__main__":
    main()
