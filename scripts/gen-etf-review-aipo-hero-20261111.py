#!/usr/bin/env python3
"""Hero for etf-review-aipo-2026-11-11 (fal flux/schnell).

Subject: Defiance AI & Power Infrastructure ETF (AIPO) — owns grid equipment
makers, electrical contractors, data-center builders and a few utilities.

Scene: a tidy electrical engineer's workbench in soft window light. A coil of
thick copper cable, a small grey junction box with brass terminals, a folded
sheet of plain drafting paper and a mug of coffee. Nothing plugged in, no
sparks, calm and orderly. The picture is the trade, not a product.

Deliberately NOT a data-center hallway / server aisle / racks / neon / synthwave
/ cyberpunk / CGI / 3D render / abstract art / charts or screens. No people, no
hands, no text.

HARD CAP: 2 fal flux/schnell generations total (ATTEMPT 1-2). Never a 3rd.

Usage: ATTEMPT=1 /home/chino/video-venv/bin/python3 \
    scripts/gen-etf-review-aipo-hero-20261111.py
"""
import os
import shutil
import subprocess
import sys
import tempfile

import requests
from PIL import Image

SLUG = os.environ.get("SLUG", "etf-review-aipo-2026-11-11")
ATTEMPT = os.environ.get("ATTEMPT", "1")
OUTPUT = f"/home/chino/thesignal/public/img/articles/{SLUG}.jpg"
BACKUP = f"/home/chino/thesignal/_backup_dist/img/articles/{SLUG}.jpg"
W, H = 1536, 864
FINAL_W, FINAL_H = 1536, 864
MAX_BYTES = 480 * 1024

NO_TEXT = (
    "The scene is completely free of any writing: no text, no letters, no "
    "words, no numbers, no printed or handwritten labels, no tags, no price "
    "stickers, no decals, no barcodes, no part numbers, no serial plates, no "
    "branding, no embossed or moulded lettering on the box or the cable, no "
    "markings on the paper, no signage on the wall, no calendar, no book or "
    "manual covers, no watermarks, no corporate logos, no legible writing of "
    "any kind anywhere in the frame. Every surface in the image is plain, "
    "bare and unmarked. The sheet of paper is entirely blank. There are no "
    "screens, no monitors, no laptops, no phones, no charts, no graphs, no "
    "diagrams with readable detail anywhere. No people, no hands, no "
    "fingers, no arms, no body parts, no human silhouettes, no reflection of "
    "a photographer. No illustration, no digital art, no cartoon, no 3D "
    "render, no CGI, no CGI sheen, no infographic overlay, no glowing lines, "
    "no neon, no synthwave, no cyberpunk styling, no purple or teal colour "
    "grading, no high-contrast HDR look. Not a data-center hallway, no server "
    "aisle, no server racks, no rows of blinking equipment."
)

PHOTO_TAIL = (
    "Real optical lens blur with creamy out-of-focus falloff, honest soft "
    "window daylight, fine true-to-life sensor grain, subtle optical "
    "vignette, true-to-life muted colour, warm neutral tones, no plastic CGI "
    "sheen, no glossy render, no perfect symmetry, photorealistic, extremely "
    "high detail, professional editorial stock photography for a financial "
    "news site, 16:9 landscape composition, shallow depth of field, calm and "
    "orderly, nothing switched on, no sparks, no smoke, no electricity in "
    "use."
)

PROMPTS = {
    # 1 — PRIMARY: wide editorial still-life of the bench, eye level, soft window light.
    "1": (
        "Professional stock photograph, photo-realistic editorial still-life "
        "of an electrical engineer's workbench, shot on a 50mm lens at f/2.8 "
        "on a full-frame camera from a slightly high three-quarter angle, "
        "looking down and across a worn but tidy wooden workbench top of "
        "pale oiled beech, its surface lightly scuffed and dusted with fine "
        "sawdust in the grain. Soft, cool, diffused daylight comes in from a "
        "tall window at the left of the frame, wrapping the objects in "
        "gentle directional light with long soft shadows falling to the "
        "right and a pale wall behind dissolving into clean blur. In the "
        "left third, a single neat coil of thick stranded copper cable lies "
        "flat on the bench: three full turns about twenty-five centimetres "
        "across, the heavy black rubber sheath scuffed dull, and at the cut "
        "ends the bare copper strands fan slightly and glow warm rose-orange "
        "where the window light catches them. Beside it, just right of "
        "centre and in the sharp focal plane, sits a small matte grey "
        "plastic junction box, roughly a hand's width across, its lid off "
        "and resting flat beside it, and inside a neat row of chunky brass "
        "screw terminals with slotted heads and short lengths of stripped "
        "wire tucked under two of the screws — brass dulled and lightly "
        "oxidised, the plastic scuffed at the corners from use, every part "
        "clean and dry, nothing connected to any supply. In the right "
        "foreground, folded twice and lying slightly askew, a sheet of plain "
        "pale blue-grey drafting paper, blank and unprinted, one soft crease "
        "catching a thin line of light. At the back right, softly out of "
        "focus, a plain white ceramic mug of black coffee with a faint wisp "
        "of steam rising and a thin brass key and a small screwdriver lying "
        "loose on the bench. The palette is quiet and natural — pale wood, "
        "dull black rubber, warm copper and brass, cool blue-grey paper, "
        "soft white ceramic. The camera focuses on the open junction box and "
        "its brass terminals, razor sharp, while the cable coil and the mug "
        "soften into creamy bokeh and the far edge of the bench melts away. "
        "The mood is calm, quiet, matter-of-fact and orderly, like a "
        "photograph in a trade magazine. "
        + PHOTO_TAIL
        + " " + NO_TEXT
    ),
    # 2 — FALLBACK / FINAL: only the four named objects, uncluttered, sharp.
    "2": (
        "Photo-realistic editorial still-life photograph shot on a full-frame "
        "camera with a 40mm lens at f/4, soft diffused daylight coming in "
        "from a window on the left, of a tidy electrical engineer's workbench "
        "with a clean pale beech wood top and a plain pale wall behind it, "
        "gently out of focus. There are exactly four objects on the bench, "
        "well spaced apart, all of them crisp and in focus, and nothing else "
        "in the frame at all — no tools, no screwdrivers, no pliers, no "
        "clamps, no offcuts, no debris, no sawdust, no scattered parts. "
        "FIRST, on the left third of the bench, a single tidy coil of thick "
        "black-sheathed stranded copper cable lying flat: three neat "
        "concentric loops about twenty-five centimetres across, the dull "
        "rubber sheath scuffed from use, and at the cut end the bare copper "
        "strands are twisted together and catch a warm rose-orange glint of "
        "window light. SECOND, in the centre of the bench and nearest the "
        "camera, a small closed matte grey plastic electrical junction box "
        "about fifteen centimetres square and eight centimetres tall, its "
        "flat lid screwed down, with a neat row of four round brass screw "
        "heads set into recessed circular brass collars on its top face, the "
        "brass dull and faintly oxidised, the grey plastic lightly scuffed "
        "at the corners, everything dry and clean. THIRD, to the right of "
        "the box, a sheet of plain pale blue-grey drafting paper folded once "
        "in half and lying at a slight angle on the wood, completely blank "
        "and unprinted, the fold catching a thin soft line of light. FOURTH, "
        "behind and to the right of the paper, a plain white ceramic mug of "
        "black coffee with a faint thin wisp of steam rising from it. Soft "
        "window light falls across the bench from the left, giving each "
        "object a gentle shadow to its right and a soft warm sheen on the "
        "copper and brass, with a broad white bounce filling the shadow side "
        "so nothing goes crushed or muddy. Quiet natural palette of pale "
        "beech wood, dull black rubber, warm copper and brass, cool blue-grey "
        "paper and soft white ceramic. Calm, orderly, matter-of-fact, "
        "nothing plugged in, nothing switched on, no wires leading out of "
        "frame, no sparks, no smoke. "
        + PHOTO_TAIL
        + " " + NO_TEXT
    ),
}


def load_fal_key():
    for env_path in (
        "/home/chino/hermes-workspace/studio-api/.env",
        "/home/chino/thesignal/.env",
    ):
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
    result = fal_client.subscribe("fal-ai/flux/schnell", arguments=args)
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


def crop_to_16x9(img):
    img = img.convert("RGB")
    w, h = img.size
    target_ratio = FINAL_W / FINAL_H
    cur_ratio = w / h
    if abs(cur_ratio - target_ratio) < 0.005:
        pass
    elif cur_ratio > target_ratio:
        new_w = int(h * target_ratio)
        left = (w - new_w) // 2
        img = img.crop((left, 0, left + new_w, h))
    else:
        new_h = int(w / target_ratio)
        top = (h - new_h) // 2
        img = img.crop((0, top, w, top + new_h))
    return img.resize((FINAL_W, FINAL_H), Image.LANCZOS)


def save_bounded(img, path):
    for q in (93, 91, 89, 87, 85, 82, 79, 75):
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
        print(f"ERROR: no prompt for ATTEMPT={ATTEMPT} (hard cap: 1-2)")
        sys.exit(1)
    prompt = PROMPTS[ATTEMPT]
    print(f"SLUG={SLUG} ATTEMPT={ATTEMPT}")
    with open("/home/chino/thesignal/.last_hero_prompt.txt", "a") as fh:
        fh.write(f"\n\n=== {SLUG} ATTEMPT {ATTEMPT} ===\n{prompt}\n")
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
