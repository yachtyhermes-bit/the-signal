#!/usr/bin/env python3
"""Generate hero for qcom-handset-bottom-memory-cost-test-2026 (fal flux/schnell).

Subject: Qualcomm (QCOM) — the company that designs the Snapdragon system-on-chip
that sits inside Android smartphones. Angle: the AI memory boom (DRAM/HBM demand
from data centers) has driven memory prices so high that handset makers are
cutting build plans, so a phone-chip designer is being taxed by a shortage it
does not sell into.

MANDATORY SCENE FAMILY: a PHONE / HANDHELD DEVICE scene — a handset logic board
on a repair bench, a handset inspection line, or DRAM modules beside a phone.
NOT a data center, NOT a server aisle, NOT a fab cleanroom, NOT a semiconductor
design studio (that was the earlier ARM hero).

Rules:
- PHOTO-REALISTIC editorial stock photograph ONLY. No illustration, digital art,
  CGI, render, neon, synthwave, glowing lines, geometric patterns, holograms or
  HUD overlays.
- TEXT-FREE: no legible text, silkscreen printing, labels, numbers, logos, brand
  names or watermarks anywhere — screens are off, blank or featureless.
- Generate 1440x810, finalize 1536x864, hard cap 400KB.
- Hard cap: at most 3 FAL generations (ATTEMPT 1..3).

Usage: ATTEMPT=1 /home/chino/video-venv/bin/python3 \
  scripts/gen-qcom-handset-bottom-memory-cost-test-hero-20261101.py
"""
import os
import sys
import requests
from PIL import Image

SLUG = os.environ.get("SLUG", "qcom-handset-bottom-memory-cost-test-2026")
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
    # 1 — macro: handset logic board on a repair bench, SoC + stacked memory in focus
    "1": (
        "Photo-realistic professional editorial stock photograph, extreme "
        "macro, shot at a low three-quarter angle across a phone repair "
        "technician's workbench. In tack-sharp focus in the centre of the "
        "frame: a bare smartphone logic board lying flat on a matte dark "
        "antistatic work mat — a slim dark green-black circuit board roughly "
        "a hand's width across, crowded with tiny surface-mount capacitors, "
        "shielding cans, a ribbon connector socket and fine copper traces. "
        "Near the centre of the board, one large square chip package sits "
        "proud of the substrate with a clean brushed-metal lid, and beside "
        "it a smaller stacked package of memory dies with visible thin "
        "layered edges and a neat perimeter of solder bumps, its top surface "
        "plain and unmarked. Everything is clean, dust-free and precisely "
        "machined, the metal lids catching a soft warm highlight. A "
        "technician's hands enter from the upper right, holding a fine "
        "tweezers over the board, only the fingertips and a plain dark "
        "sleeve cuff visible and softly blurred. Around the board on the "
        "bench: a black plastic spudger, a small coil of solder wick, a "
        "brass-tipped screwdriver, a shallow tray of tiny screws, and the "
        "open rear shell of the handset lying face-down beside it with its "
        "camera module visible, all unmarked. Behind, the bench dissolves "
        "into creamy darkness with a warm desklamp glow at the upper left "
        "and the blurred shape of a magnifier lamp arm. Warm workshop "
        "lighting, amber highlights against cool shadow, honest wear on the "
        "bench surface. Shot on a full-frame camera with a 100mm macro lens "
        "at f/2.8, extremely shallow depth of field — the chip packages and "
        "the nearest traces razor sharp, the frame edges and background "
        "melting into smooth optical bokeh, natural fine sensor grain, "
        "subtle vignette, slightly imperfect handheld framing, real "
        "photograph not a render. 16:9 landscape composition. " + NO_TEXT
    ),
    # 2 — row of finished handsets on an inspection line, one face-up blank screen
    "2": (
        "Photo-realistic professional editorial stock photograph of a "
        "smartphone assembly plant inspection station, shot from a low "
        "three-quarter angle along a long stainless-steel inspection "
        "surface. A neat row of finished black glass-and-metal smartphones "
        "lies in a precise line receding into the frame, each face-down or "
        "edge-on except the one nearest the camera, which lies face-up with "
        "its screen completely dark and blank — a smooth featureless black "
        "glass panel reflecting a soft rectangular highlight from the "
        "overhead light, with no interface, no icons and no content of any "
        "kind. The handsets are identical, unbranded, with plain matte "
        "metal frames and no printing on the bezels or rear housings. "
        "Beneath and around them the brushed steel surface is clean and "
        "faintly scratched, carrying a few small unmarked white foam "
        "cradles and a plain grey antistatic tray of components pushed to "
        "the left edge out of focus. In the soft background the inspection "
        "line continues as a blurred band of cool grey machinery, an "
        "overhead diffused light panel and a pale wall, all out of focus. "
        "Realistic industrial lighting: cool even overhead illumination "
        "with a warm bounce along the steel, soft directional shadows, "
        "clean specular highlights on the glass. Shot on a full-frame "
        "camera with a 50mm lens at f/2.2, shallow depth of field — the "
        "nearest handset sharp and the receding row softening gently into "
        "bokeh, real optical blur, natural fine sensor grain, honest "
        "contrast, subtle vignette, documentary realism, no CGI gloss, no "
        "symmetry. 16:9 landscape composition. " + NO_TEXT
    ),
    # 3 — macro: bare DRAM chips / memory modules stacked beside a smartphone
    "3": (
        "Photo-realistic professional editorial stock photograph, macro, "
        "shot at a low angle across a matte warm-grey studio surface. On "
        "the left, a small tidy stack of bare DRAM memory chips — flat "
        "rectangular black plastic packages with fine rows of silver solder "
        "legs along two edges, their top surfaces plain and completely "
        "unmarked, one chip lying loose in front of the stack at a slight "
        "angle, all with crisp moulded edges and a faint satin sheen. Beside "
        "them on the right, a single long green memory module stands on its "
        "edge, its black memory packages and gold contact fingers catching "
        "the light, the small clips at each end plain and unbranded. In the "
        "right third of the frame, a modern smartphone lies flat on its "
        "back, face-down, its plain dark rear glass panel and slim metal "
        "frame visible, the camera module a small dark raised island with "
        "two lenses, nothing printed anywhere on the housing. Soft "
        "directional light rakes from the upper left, casting short clean "
        "shadows of the chip stack and the module across the grey surface, "
        "with cool specular highlights on the solder legs and warm-neutral "
        "shadow detail. Shot on a full-frame camera with a 100mm macro lens "
        "at f/2.8, very shallow depth of field — the front chip and the "
        "module's gold fingers tack sharp, the background falling away into "
        "smooth creamy bokeh, real optical defocus, visible fine dust and a "
        "faint fingerprint on the glass, natural film grain, subtle "
        "vignette, unretouched colour. 16:9 landscape composition. "
        + NO_TEXT
    ),
    # 4 — fallback: hands holding a dark handset in a bright electronics lab
    "4": (
        "Photo-realistic professional editorial stock photograph of a "
        "person's hands holding a modern smartphone in a bright, modern "
        "electronics laboratory. The hands enter from the lower edge of the "
        "frame, cradling the handset at a slight angle toward the camera — "
        "the screen is switched off, a completely blank dark glass panel "
        "with a soft even reflection and no content, and the bezel and rear "
        "housing are plain with no printing or badges. The person wears a "
        "plain grey long-sleeve shirt, only the forearms and hands visible, "
        "fingers relaxed and naturally posed. Behind them the lab is bright "
        "and out of focus: white benchtops, blurred grey instrument "
        "housings, a rack of unmarked equipment, a pale wall and tall "
        "windows spilling soft cool daylight, everything dissolving into "
        "creamy bokeh with no readable labels anywhere. Warm neutral colour "
        "grade with cool daylight highlights, soft directional shadows, "
        "clean and contemporary. Shot on a full-frame camera with an 85mm "
        "lens at f/1.8, shallow depth of field with the handset and the "
        "fingers nearest the lens sharp and the background fully defocused, "
        "real optical blur, natural fine sensor grain, honest exposure, "
        "subtle vignette, slightly imperfect framing. 16:9 landscape "
        "composition. " + NO_TEXT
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
    if ATTEMPT == "4":
        print("WARNING: ATTEMPT=4 is the fallback and must not be used after "
              "a 4th generation; hard cap is 3 generations.")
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
