#!/usr/bin/env python3
"""Generate hero for alab-connectivity-multiple-analyst-reset-2026 (fal flux/schnell).

Subject: Astera Labs (ALAB) — AI rack connectivity: PCIe retimers, Scorpio fabric
switches, Aries smart cable modules. Story: Wall Street upgrades after a four-day
rally; copper connectivity proves hard to kill next to the optical pivot.

Scene must match the article alt text and differ from the two previous ALAB
heroes (both macro connector close-ups, one on steel with a dark sleeve, one
held in a blue nitrile glove):
a WIDER over-the-bench view of a hardware validation lab — a small brushed
aluminium connectivity module with a row of gold edge contacts sitting on a
dark blue-grey antistatic mat, two copper flyover cable assemblies curving out
of it, oscilloscope probes clipped to a test point beside it, a blurred
technician in the far background, warm late-afternoon window light.

Rules:
- PHOTO-REALISTIC stock photograph ONLY. No digital art, no neon, no CGI look.
- TEXT-FREE: no letters/numbers/logos/markings on mat, bench, probes, module.
- No human faces. Technician only as a soft out-of-focus shape in the background.
- Generate 1440x810, finalize 1536x864 center-crop, JPEG under 400KB.
- Hard cap: at most 2 FAL generations (ATTEMPT 1..2).

Usage: ATTEMPT=1 /home/chino/video-venv/bin/python3 scripts/gen-alab-connectivity-multiple-hero-20261218.py
"""
import os
import sys
import requests
from PIL import Image

SLUG = os.environ.get("SLUG", "alab-connectivity-multiple-analyst-reset-2026")
ATTEMPT = os.environ.get("ATTEMPT", "1")
OUTPUT = f"/home/chino/thesignal/public/img/articles/{SLUG}.jpg"
BACKUP = f"/home/chino/thesignal/_backup_dist/img/articles/{SLUG}.jpg"
W, H = 1440, 810  # 16:9 generation size
FINAL_W, FINAL_H = 1536, 864
MAX_BYTES = 400 * 1024

NO_TEXT = (
    "Every surface is plain and unmarked: no text, no letters, no numbers, "
    "no labels, no silkscreen printing, no printed markings on the circuit "
    "board, the connector shells, the oscilloscope or the bench, no logos, "
    "no brand names, no part numbers, no signage, no screens, no watermark, "
    "no caption, no illustration, no digital art, no cartoon, no 3D render, "
    "no CGI, no neon, no glowing lines, no synthwave, no geometric patterns, "
    "no abstract art, no charts, no sci-fi, no server racks, "
    "no data center aisle, no long hallway."
)

PROMPTS = {
    # 1 — over-the-bench lab view, antistatic mat, module + copper flyovers
    "1": (
        "Photo-realistic professional industrial stock photograph, over-the-bench "
        "view across a hardware validation laboratory workbench, shallow depth of "
        "field with the focus plane on the small module in the centre of the "
        "frame: a compact rectangular brushed aluminium connectivity module sits on "
        "a dark blue-grey antistatic mat, its front edge showing a neat row of "
        "tiny gold edge contacts, a machined aluminium heat spreader covering the "
        "rest of the top face, plain and unmarked. Two slim copper flyover cable "
        "assemblies sweep out of the module in tall rigid arcs toward the right "
        "and drop down to a test fixture just out of focus, the flat twinax spans "
        "a warm reddish copper colour with subtle sheen, small black connector "
        "blocks at their ends. Beside the mat a pair of oscilloscope probes with "
        "grey plastic bodies are clipped to a small test point, their thin leads "
        "curving away into soft bokeh, the oscilloscope itself only a blurred "
        "dark shape at the edge of the frame with no readable display. In the far "
        "background a technician in a dark grey shirt is a soft out-of-focus shape "
        "leaning over another bench, no face readable. Warm late-afternoon window "
        "light rakes in from the upper left, cool fluorescent fill from the right, "
        "soft shadows under the mat, a light ash laminate bench surface with faint "
        "scuffs, a visible ESD wrist strap and grounding clip at the frame edge. "
        "Palette of warm copper, brushed aluminium, dark slate blue and warm "
        "neutral white. Shot on a full-frame camera with a 50mm lens at f2.8, "
        "16:9 landscape composition, realistic micro-texture, fine sensor grain, "
        "unretouched natural colour, documentary lab realism. " + NO_TEXT
    ),
    # 2 — wider with more bench context, copper arches as the dominant line
    "2": (
        "Photo-realistic professional industrial stock photograph, wider "
        "three-quarter view along a hardware validation laboratory workbench in "
        "soft daylight, shallow depth of field focused on a small aluminium "
        "connectivity module in the mid-ground: the module is a compact "
        "rectangular metal block with a plain brushed lid and a row of fine gold "
        "edge contacts along its near side, sitting centred on a dark blue-grey "
        "antistatic mat. From its right side two rigid copper flyover cable "
        "assemblies rise in tall arcs and sweep across to a rack-mount test "
        "fixture at the right edge of the frame, the flat twinax cable spans a "
        "rich reddish copper with silver braid exposed at the terminations, black "
        "moulded strain reliefs at each end. An oscilloscope probe holder with two "
        "grey passive probes clips onto a test header beside the mat, their thin "
        "leads trailing off into soft bokeh, the scope screen turned away from "
        "the camera and unreadable. Beyond the bench a technician in a grey "
        "long-sleeve shirt stands with his back to the camera, a soft blurred "
        "shape, no face visible. Warm afternoon sunlight through a window off to "
        "the left, cool overhead fill, dust in the air, a light ash laminate bench "
        "with faint handling scuffs and a small tray of screws at the near edge. "
        "Palette of copper orange, brushed aluminium, slate blue and warm neutral "
        "white. Shot on a full-frame camera with a 35mm lens at f2.5, 16:9 "
        "landscape composition, realistic micro-texture, fine sensor grain, "
        "unretouched natural colour, documentary lab realism. " + NO_TEXT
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
