#!/usr/bin/env python3
"""Cron regen: ionq-encryption-panic-classical-fix-2026 hero.

First hero carried a hallucinated manufacturer badge on the cryostat collar
(cursive pseudo-brand "ARIENTO" plus scribbled spec lines). Dense machined
hardware with a collar seam is a magnet for Flux to invent a plate, so this
pass removes every sticker/label and backs the camera off so no small face is
readable, then falls back to a wider lab view with the chandelier partly out
of the focal plane.

Usage:
  ATTEMPT=A /home/chino/video-venv/bin/python3 scripts/regen-ionq-cryostat-hero-20261203.py
  ATTEMPT=B /home/chino/video-venv/bin/python3 scripts/regen-ionq-cryostat-hero-20261203.py
"""

import os
import shutil
import sys

import requests

SLUG = os.environ.get("SLUG", "ionq-encryption-panic-classical-fix-2026")
ATTEMPT = os.environ.get("ATTEMPT", "A")
W, H = 1536, 864
FINAL_W, FINAL_H = 1920, 1080

OUT_LIVE = "/home/chino/thesignal/public/img/articles/" + SLUG + ".jpg"
OUT_MIRROR = "/home/chino/thesignal/_backup_dist/img/articles/" + SLUG + ".jpg"

NO_TEXT = (
    "No lettering anywhere in the frame: no text, no letters, no words, no "
    "numbers, no manufacturer badge, no rating plate, no spec label, no "
    "sticker, no decal, no stencil, no silkscreen, no serial or model number, "
    "no barcode, no logo, no brand name, no watermark, no caption, no "
    "signature, no chalkboard or whiteboard writing, no signage. Every metal "
    "surface is plain, bare, unmarked and free of any printed or stuck-on "
    "plate. No illustration, no digital art, no 3D render, no CGI, no neon, "
    "no glowing UI, no hologram, no sci-fi set."
)

PROMPTS = {
    # A — same subject, wider, all four plates blank, no collar badge in view.
    "A": (
        "A genuine documentary photograph taken with an 85mm lens in a working "
        "cryogenics laboratory, real camera and real optics, definitely not a "
        "render: a gold-plated copper dilution refrigerator, the stacked "
        "chandelier of circular plates joined by fine braided coaxial cables, "
        "hangs from a steel frame in the middle distance of the frame, seen "
        "just below eye level against a plain painted concrete wall. The "
        "plates are bare polished gold and copper, their surfaces completely "
        "blank and unmarked, with soft warm reflections and a little tarnish "
        "in the crevices. The camera stands several metres back so the whole "
        "assembly fits comfortably in frame with air and wall around it, and "
        "the nearest foreground is an out-of-focus optical bench with a "
        "stainless rail and white coaxial patch leads. Cool overhead "
        "fluorescent light from the ceiling, a warm practical lamp far left, "
        "gentle falloff into the corners of the room. Moderate depth of field "
        "with the chandelier acceptably sharp and the foreground and rear "
        "wall softened, honest uneven white balance, natural sensor noise, "
        "very slight grain, mild vignetting. Photo-realistic, high detail, "
        "editorial stock photography, 16:9 landscape composition. " + NO_TEXT
    ),
    # B — different subject: the ion trap chip and vacuum hardware, no plate face.
    "B2": (
        "A genuine macro photograph taken in a physics laboratory with a "
        "100mm macro lens at f/2.8, real hardware, not a render: a small "
        "gold-plated vacuum chamber sits open on a brushed stainless steel "
        "bench, its hinged circular lid swung back and out of focus, and "
        "inside on a ceramic mount rests a tiny square ion-trap chip whose "
        "surface is a plane of fine gold electrodes with thin dark gaps "
        "between them, catching a soft warm specular highlight near the "
        "centre of frame. Fine copper gasket rings, a torque wrench and a "
        "pair of white nitrile gloves lie on the bench around it, thrown "
        "softly out of focus. Clean cool laboratory overhead light with a "
        "faint warm fill from the left, gentle shadow under the lid edge, "
        "natural falloff into the background where a rack of grey "
        "electronics fades into bokeh. Very shallow depth of field, the trap "
        "electrodes sharp in a narrow band and everything else dissolving, "
        "honest white balance, natural sensor noise, slight grain, mild "
        "vignette, no studio gloss. Photo-realistic, very high detail, "
        "editorial stock photography, 16:9 landscape composition. " + NO_TEXT
    ),
    # C — optical bench: anodised aluminium, glass and laser light; no plated
    # faces in the frame, so there is nothing for a fake badge to sit on.
    "C": (
        "A genuine documentary photograph taken in a darkened quantum optics "
        "laboratory with a 50mm lens at f/2, real camera and real optics, "
        "definitely not a render: a black anodised optical table fills the "
        "lower half of the frame, crowded with small mirror mounts, lens "
        "tubes and polarising rotators, and a thin violet-blue laser beam "
        "runs from a small cylindrical head in the left foreground across "
        "the table through a row of glass optics, bending at two mirrors and "
        "diving into a gold-coloured vacuum window on a dark housing at the "
        "right edge. Every surface is plain: matte black machined aluminium, "
        "bare stainless posts, clean glass, no plate or panel facing the "
        "lens. A pair of white nitrile gloves and a stray hex key lie on the "
        "table edge in soft focus. The room is lit only by the beam's "
        "scatter and one dim warm desk lamp behind, so the background wall "
        "and a rack of dark electronics fall away into deep shadow and "
        "bokeh. Very shallow depth of field focused on the middle of the "
        "beam path, the near optics and far housing both melting out, "
        "natural sensor noise, honest colour, mild vignette, faint dust "
        "motes catching the light. Photo-realistic, high detail, editorial "
        "stock photography, 16:9 landscape composition. " + NO_TEXT
    ),
    # B — wide lab view, apparatus mostly in soft focus, nothing small readable.
    "B": (
        "An ordinary, slightly underexposed photograph taken handheld with a "
        "35mm lens at f/2, real hardware, not a render: a long narrow physics "
        "laboratory room with two gold-plated dilution refrigerator "
        "assemblies standing along the left wall, their stacked circular "
        "plates and coiled cabling receding in perspective, a stainless steel "
        "optical table with lenses and a fibre spool in the middle of the "
        "room, and worn grey epoxy floor leading away from the camera. The "
        "apparatus sits well back in the frame and slightly out of focus, so "
        "it reads as shape, metal and warm reflection rather than fine "
        "detail; no small surface in the room faces the lens sharply enough "
        "to read anything on it. A single cool ceiling fixture and a warm "
        "desk lamp on a bench to the right light the room unevenly, shadow "
        "pooling along the base of the wall. Modest depth of field with "
        "natural optical falloff, cluttered unposed framing, real highlight "
        "bloom on the metal, visible noise in the shadows, mild vignetting, "
        "honest mixed white balance. No studio lighting, no CGI sheen, no "
        "product-render polish. Photo-realistic, high detail, documentary "
        "editorial photography, 16:9 landscape composition. " + NO_TEXT
    ),
}


def load_fal_key():
    for p in ("/home/chino/hermes-workspace/studio-api/.env",
              "/home/chino/.hermes/profiles/yachty/.env"):
        if os.path.exists(p):
            with open(p, errors="ignore") as fh:
                for line in fh:
                    if line.strip().startswith("FAL_KEY="):
                        key = line.split("=", 1)[1].strip().strip('"').strip("'")
                        if key:
                            os.environ["FAL_KEY"] = key
                            return key
    real_path = "/home/chino/video_output/.fal_real"
    if os.path.exists(real_path):
        with open(real_path) as fh:
            raw = fh.read().strip().split("\n")[0]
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
    steps = int(os.environ.get("STEPS", "28" if ("dev" in model or "pro" in model) else "4"))
    print("Generating with " + model + " steps=" + str(steps))
    args = {
        "prompt": prompt,
        "image_size": {"width": W, "height": H},
        "num_inference_steps": steps,
        "enable_safety_checker": False,
    }
    seed = os.environ.get("SEED")
    if seed:
        args["seed"] = int(seed)
    result = fal_client.subscribe(model, arguments=args)
    url = None
    if result.get("images"):
        url = result["images"][0]["url"]
    elif result.get("output"):
        url = result["output"]
    elif result.get("image"):
        url = result["image"]
    if not url:
        print("ERROR: no image url: " + str(result))
        sys.exit(1)
    print("URL: " + url)
    r = requests.get(url, timeout=120)
    r.raise_for_status()
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "wb") as fh:
        fh.write(r.content)
    from PIL import Image

    img = Image.open(out_path)
    print("Downloaded " + out_path + " " + str(img.size) + " " + str(len(r.content)) + "b")
    return img


def crop_to_16x9(img):
    from PIL import Image

    target = FINAL_W / FINAL_H
    w, h = img.size
    cur = w / h
    if cur > target:
        nw = int(h * target)
        left = (w - nw) // 2
        img = img.crop((left, 0, left + nw, h))
    elif cur < target:
        nh = int(w / target)
        top = (h - nh) // 2
        img = img.crop((0, top, w, top + nh))
    if img.size != (FINAL_W, FINAL_H):
        img = img.resize((FINAL_W, FINAL_H), Image.LANCZOS)
    return img


def main():
    if ATTEMPT not in PROMPTS:
        print("ERROR: no prompt for ATTEMPT=" + ATTEMPT)
        sys.exit(1)
    print("SLUG=" + SLUG + " ATTEMPT=" + ATTEMPT)
    img = crop_to_16x9(generate(PROMPTS[ATTEMPT], OUT_LIVE))
    img.save(OUT_LIVE, "JPEG", quality=92, optimize=True, progressive=True)
    if os.path.getsize(OUT_LIVE) < 102400:
        img.save(OUT_LIVE, "JPEG", quality=97, optimize=True, progressive=True)
    os.makedirs(os.path.dirname(OUT_MIRROR), exist_ok=True)
    shutil.copy2(OUT_LIVE, OUT_MIRROR)
    print("FINAL " + OUT_LIVE + " " + str(img.size) + " " + str(os.path.getsize(OUT_LIVE)) + "b")


if __name__ == "__main__":
    main()
