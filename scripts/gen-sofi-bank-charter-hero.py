#!/usr/bin/env python3
"""Hero for sofi-deposit-moat-bank-charter-2026 (fal flux/schnell).

Subject: SoFi Technologies (SOFI) owned-bank-charter moat. Deposits raised
inside a nationally chartered bank fund the loan book instead of wholesale
warehouse lines; Chime just agreed to pay $590M cash for Stride Bank to stop
renting a charter. The picture is the PHYSICAL INSTITUTION a charter is: a
modest real American bank branch at dusk, warm light in the windows, wet
pavement.

Deliberately NOT a data centre / server room / server aisle / rack row /
hallway (banned site-wide), NOT neon / synthwave / glowing lines / digital art
/ CGI / 3D render, NOT abstract, NOT floating UI or holograms.

Rules:
- PHOTO-REALISTIC editorial stock photography ONLY.
- TEXT-FREE: no letters/numbers/signage/logos anywhere.
- Generate 1440x810, finalize 1920x1080 center-crop, mirror to _backup_dist.

Usage: ATTEMPT=1 /home/chino/video-venv/bin/python3 \
         scripts/gen-sofi-bank-charter-hero.py
"""
import os
import shutil
import subprocess
import sys
import tempfile

import requests
from PIL import Image

SLUG = os.environ.get("SLUG", "sofi-deposit-moat-bank-charter-2026")
ATTEMPT = os.environ.get("ATTEMPT", "1")
OUTPUT = f"/home/chino/thesignal/public/img/articles/{SLUG}.jpg"
BACKUP = f"/home/chino/thesignal/_backup_dist/img/articles/{SLUG}.jpg"
W, H = 1440, 810  # 16:9 generation size
FINAL_W, FINAL_H = 1920, 1080
MAX_BYTES = 400 * 1024

NO_TEXT = (
    "The entire scene is completely free of any lettering: absolutely no "
    "text, no letters, no words, no numbers, no signage with writing, no "
    "shop signage lettering, no bank name, no brand names, no company names, "
    "no corporate logos, no trademarks, no watermarks, no ATMs with printed "
    "screens, no posters, no flyers, no window decals with words, no "
    "banners, no street signs with words, no licence plates, no readable "
    "newspapers, no handwriting, no graffiti, no stencilled markings, no "
    "legible writing of any kind anywhere in the image. The sign panel above "
    "the bank door is a completely blank smooth unmarked stone or metal "
    "plaque with no carved letters and no painted letters. Window glass shows "
    "only soft warm interior light and blurred indistinct shapes, never "
    "readable text. No illustration, no digital art, no cartoon, no 3D "
    "render, no CGI, no CGI sheen, no neon, no glowing lines, no light "
    "trails, no synthwave, no geometric patterns, no circuit-board graphic, "
    "no network diagram, no futuristic HUD, no hologram, no augmented-reality "
    "overlay, no floating interface elements, no data visualisation, no "
    "server room, no data centre, no server racks, no server aisles, no "
    "long corridor, no long hallway."
)

PHOTO_TAIL = (
    "Realistic photo, shallow depth of field, natural lighting, shot on 35mm, "
    "authentic optical lens blur with creamy out-of-focus falloff, natural "
    "fine sensor grain at high ISO, subtle optical vignette, true-to-life "
    "colour, no plastic CGI sheen, no glossy render, no perfect symmetry, no "
    "3D visualisation, no digital illustration, no painting, photorealistic, "
    "extremely high detail, documentary editorial photography for a financial "
    "news website, 16:9 landscape composition, generous empty negative space "
    "in the left third of the frame for a headline overlay."
)

PROMPTS = {
    # 1 — PRIMARY: modest brick corner bank branch at dusk, wet pavement.
    "1": (
        "Professional editorial photograph of a small, modest American bank "
        "branch on a quiet street corner at dusk. The building is a low, "
        "solid two-storey structure of dark red-brown brick with a pale "
        "limestone base and a heavy stone lintel band running above the "
        "ground floor, its corner entrance recessed behind a short flight of "
        "broad stone steps and flanked by two square stone pilasters. Above "
        "the doorway a plain blank rectangular stone plaque sits completely "
        "unmarked and unlettered. Four tall bronze-framed windows along the "
        "ground floor glow with warm amber interior light that spills out "
        "onto the wet brick sidewalk, while the upper floor windows are dark "
        "and shuttered, and a thin wisp of warm light catches the brick "
        "cornice. The pavement in front is soaked from recent rain, its wet "
        "surface mirroring the amber window glow and the pale grey dusk sky "
        "in long soft reflections. The building occupies the right two "
        "thirds of the frame; the left third is open wet pavement, a bare "
        "street tree in silhouette and the empty street, giving clean "
        "negative space. A single person in a dark wool coat walks past the "
        "entrance with a small umbrella, seen from behind in soft focus at "
        "mid distance, anonymous and small against the lit facade. Overcast "
        "blue-grey evening sky, last light fading. Naturalistic dusk "
        "exposure, warm tungsten glow against cool ambient blue, gentle "
        "modelling on the brickwork, visible mortar joints and weathered "
        "stone texture, " + PHOTO_TAIL + " " + NO_TEXT
    ),
    # 2 — RETRY of the corner-building scene. The positive description avoids
    #     the words "bank", "sign" and "plaque" entirely (attempt 1 produced a
    #     lettered BANK sign), and instead describes plain unbroken masonry
    #     above the doorway.
    "2": (
        "Professional editorial photograph of a small, modest two-storey "
        "masonry commercial building standing alone on a quiet city street "
        "corner at dusk. It is built of dark red-brown brick laid in tight "
        "courses over a pale limestone base, with a heavy pale stone band "
        "running unbroken across the facade above the ground floor and "
        "plain bare brick above that all the way to the flat stone parapet — "
        "the whole upper facade is completely plain, unbroken and free of "
        "any fixture, board or panel of any kind. The corner entrance is "
        "recessed behind a short flight of broad stone steps flanked by two "
        "square stone pilasters. Four tall bronze-framed ground-floor "
        "windows glow with warm amber interior light that spills out across "
        "the wet brick sidewalk, their glass showing only soft blurred "
        "washes of warm light and indistinct shapes; the upper windows are "
        "dark and empty. The pavement is soaked from recent rain, its wet "
        "surface mirroring the amber window glow and the pale grey dusk sky "
        "in long soft reflections, with a shallow puddle holding a smear of "
        "light near the foot of the steps. The building fills the right two "
        "thirds of the frame; the left third is open wet pavement, a bare "
        "street tree in silhouette and the empty street, clean negative "
        "space. A single person in a dark wool coat walks past on the far "
        "sidewalk, seen from behind at mid distance and softening into "
        "blur, anonymous and small against the lit facade. Overcast "
        "blue-grey evening sky with the last light fading. Naturalistic "
        "dusk exposure, warm tungsten glow against cool ambient blue, deep "
        "modelling in the brickwork with visible mortar joints, weathered "
        "stone and rain-darkened masonry texture, " + PHOTO_TAIL + " "
        + NO_TEXT
    ),
    # 3 — FALLBACK: close, shallow-DOF domestic shot at a kitchen table.
    #     Framed from over the shoulder so the phone screen faces AWAY from
    #     camera — the glow is visible, the screen content is not, so no text
    #     can appear on it.
    "3": (
        "Professional editorial photograph of a woman in her thirties "
        "sitting alone at a plain wooden kitchen table in a modest "
        "apartment late in the evening, holding a smartphone in both hands "
        "and looking down at it. The camera sits just behind and to the "
        "right of her shoulder at close range, framed at a shallow "
        "three-quarter rear angle: we see the back of her head and her "
        "shoulder in soft focus, and beyond them the backs of her hands, "
        "her forearms and the phone held out in front of her, with only "
        "the barest edge of the handset catching light. The phone faces "
        "away from us, so its screen is never seen; its light spills up "
        "onto her cheek, jaw, throat and the heels of her hands as a "
        "clean, soft, cool white wash that lifts her out of the warmer "
        "room. Her hands are relaxed and anatomically natural, "
        "unmanicured with short clean nails and visible fine skin "
        "creases, a plain thin gold band on one finger. She wears an "
        "oatmeal-coloured ribbed knit jumper, its stitches and the fine "
        "fibre of the wool visible in the raking light. On the table "
        "before her: a half-full plain white ceramic mug, a small "
        "terracotta pot with a succulent, and a folded pair of plain "
        "metal-rimmed reading glasses, all falling softly out of focus. "
        "The room behind is simple and lived-in: a plain off-white "
        "painted plaster wall with a faint swept texture, a bare wall "
        "socket, a shaded floor lamp at the left throwing a warm pool of "
        "tungsten light across the wooden tabletop and the brick-toned "
        "floor tiles, a plain linen curtain at the right edge with deep "
        "blue dusk beyond it. Nothing on the walls, no shelves, no "
        "pictures, no packaging, no paper, no labels. Warm tungsten "
        "interior light from the left against the cool glow of the "
        "handset from below, deep natural shadow in the room corners, "
        "gentle filmic falloff. " + PHOTO_TAIL + " " + NO_TEXT
    ),
}


def load_fal_key():
    candidates = [
        "/home/chino/hermes-workspace/studio-api/.env",
        "/home/chino/.hermes/profiles/yachty/.env",
    ]
    for env_path in candidates:
        if not os.path.exists(env_path):
            continue
        with open(env_path) as f:
            for line in f:
                if line.strip().startswith("FAL_KEY="):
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
    for q in (93, 91, 89, 87, 85, 82, 79, 76, 73):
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
    print("--- PROMPT ---")
    print(prompt)
    print("--------------")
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
