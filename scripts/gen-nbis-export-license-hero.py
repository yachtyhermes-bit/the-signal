#!/usr/bin/env python3
"""Hero image for nbis-export-license-sovereign-ai-cloud-2026.

Story: a US export-control rule that licenses remote access to advanced AI
chips/servers, and what it means for Nebius — a European AI cloud operator with
data centers in Finland.

Required scene: EXTERIOR architectural photograph of a large modern AI data-center
campus in a Nordic landscape. Snow on the ground, birch trees, dusk light, a row
of high-voltage lattice pylons and power lines leading toward the building, faint
industrial cooling units on the roof. Must read as a real place in Finland/Sweden
in winter.

Banned: server room / aisle / racks, abstract or digital art, neon, glowing lines,
geometric patterns, text/signage/logos, faces, CGI look.

Usage: /home/chino/video-venv/bin/python3 gen-nbis-export-license-hero.py [1|2|3]
"""
import io
import os
import sys

import requests
from PIL import Image

SLUG = "nbis-export-license-sovereign-ai-cloud-2026"

TARGET_W, TARGET_H = 1536, 864
OUT_DIR = "/home/chino/thesignal/public/img/articles"
BACKUP_DIR = "/home/chino/thesignal/_backup_dist/img/articles"

GUARD = (
    "No text, no letters, no numbers, no signage, no labels, no logos, no brand marks, "
    "no screens, no monitors, no displays, no UI, no people, no faces, no illustration, "
    "no digital art, no CGI look, no 3D render, no neon, no glowing lines, no light trails, "
    "no holograms, no abstract shapes, no geometric patterns, no server room, "
    "no data-center hallway, no server aisle, no racks of servers, no cable trays indoors."
)

PROMPTS = {
    # 1 — hero framing: dusk, birches on the left, pylon row leading in
    1: (
        "Photo-realistic architectural photograph, wide establishing shot of a large modern "
        "AI data-center campus in a Nordic winter landscape at dusk. A long, low, pale grey "
        "and white metal-clad industrial hall with a flat roof and a dense row of grey "
        "rooftop cooling units and air-handling plant sits in the middle distance, a smaller "
        "grey annex beside it with a plain concrete wall. Thick snow covers the open ground, "
        "the service road and the roof edges, with ploughed snowbanks along the verge. A "
        "stand of bare white birch trees with dark winter branches frames the left third of "
        "the frame in soft focus. A row of tall steel lattice high-voltage transmission "
        "pylons crosses the middle ground diagonally, heavy cables sagging from pylon to "
        "pylon and leading the eye toward the building. Late blue-hour dusk, a low band of "
        "pale apricot light on the horizon under a heavy cold blue-grey sky, a few warm "
        "windows lit deep inside the building, snow reading blue in the shadows. Shot on a "
        "full-frame camera, 50mm, f/4, shallow depth of field with the birches soft and the "
        "campus sharp, natural realistic lighting, crisp fine detail, editorial news "
        "photography, empty sky and open snow in the upper left for text overlay. " + GUARD
    ),
    # 2 — slightly elevated, pylons foreground, birches right
    2: (
        "Photo-realistic documentary photograph of a Nordic AI data-center campus in winter, "
        "shot at dusk from a low snow-covered rise. Very large low white and light-grey "
        "industrial buildings with flat roofs and banks of grey rooftop cooling units stretch "
        "across a snow-covered site, a small grey electrical substation with transformers and "
        "busbars beside them, an unmarked chain-link perimeter fence half buried in snow. Two "
        "tall steel lattice high-voltage pylons rise from the snow in the foreground with "
        "thick cables strung overhead across the frame, a line of further pylons receding "
        "toward the buildings. Bare birch trees with pale trunks and fine dark branches stand "
        "in the near right of the frame, slightly out of focus. Deep blue winter twilight, "
        "the last pale amber light along the western horizon, cold desaturated palette, snow "
        "drifting against the building walls, dark spruce treeline on the far horizon. Long "
        "lens compression, f/5.6, shallow depth of field, natural realistic lighting, "
        "authentic editorial press photograph, sharp fine detail, 4K. " + GUARD
    ),
    # 3 — ground level, wide sky, birches cluster, cooling units clear
    3: (
        "Photo-realistic architectural photograph of a modern Nordic AI data-center campus "
        "under a cold winter dusk sky, shot at ground level across an empty snow-covered "
        "field. A huge low white industrial building with a flat roof and a long regular row "
        "of grey rooftop cooling units and ventilation stacks fills the middle distance, a "
        "second lower grey building and a plain grey transformer kiosk behind it, faint tyre "
        "tracks and dry grass stems poking through the snow in the foreground. Steel lattice "
        "high-voltage pylons stand in the snow at the left with cables curving up and out of "
        "the top of the frame, more pylons marching away toward the building. A cluster of "
        "leafless white birch trees at the right edge of the frame, softly out of focus. "
        "Overcast blue-hour light, pale grey-white and slate blue sky with a thin warm glow "
        "low on the horizon, no hard shadows, cold muted colours, a couple of small lit "
        "windows in the building. Wide establishing shot, 35mm, f/4, shallow depth of field, "
        "natural realistic lighting, editorial photojournalism, sharp fine detail, generous "
        "open sky for text overlay. " + GUARD
    ),
}


def load_fal_key():
    if os.environ.get("FAL_KEY"):
        return
    candidates = [
        "/home/chino/hermes-workspace/studio-api/.env",
        "/home/chino/video_output/.fal_real",
    ]
    for path in candidates:
        if not os.path.exists(path):
            continue
        with open(path) as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                if line.startswith("FAL_KEY="):
                    key = line.split("=", 1)[1].strip().strip('"').strip("'")
                    if key:
                        os.environ["FAL_KEY"] = key
                        return
                if line.startswith("fal-"):
                    os.environ["FAL_KEY"] = line
                    return
    print("ERROR: FAL_KEY not found")
    sys.exit(1)


def generate(prompt):
    import fal_client

    print("Prompt: " + prompt[:240] + "...")
    result = fal_client.subscribe(
        "fal-ai/flux/schnell",
        arguments={
            "prompt": prompt,
            "image_size": {"width": 1344, "height": 768},
            "num_inference_steps": 4,
            "enable_safety_checker": False,
        },
    )
    image_url = None
    if result.get("images"):
        image_url = result["images"][0]["url"]
    elif result.get("output"):
        image_url = result["output"]
    elif result.get("image"):
        image_url = result["image"]
    if not image_url:
        raise RuntimeError("No image URL in result: " + str(list(result.keys())))
    print("Image URL: " + str(image_url))
    r = requests.get(image_url, timeout=180)
    r.raise_for_status()
    return r.content


def process_and_save(data):
    img = Image.open(io.BytesIO(data)).convert("RGB")
    w, h = img.size
    print("Raw dimensions: %dx%d" % (w, h))
    target_ratio = TARGET_W / TARGET_H
    cur_ratio = w / h
    if cur_ratio > target_ratio:
        new_w = int(h * target_ratio)
        left = (w - new_w) // 2
        img = img.crop((left, 0, left + new_w, h))
    elif cur_ratio < target_ratio:
        new_h = int(w / target_ratio)
        top = (h - new_h) // 2
        img = img.crop((0, top, w, top + new_h))
    if img.size != (TARGET_W, TARGET_H):
        img = img.resize((TARGET_W, TARGET_H), Image.LANCZOS)

    out_path = os.path.join(OUT_DIR, SLUG + ".jpg")
    os.makedirs(OUT_DIR, exist_ok=True)
    quality = 90
    img.save(out_path, "JPEG", quality=quality, optimize=True, subsampling=1)
    while os.path.getsize(out_path) > 420 * 1024 and quality > 62:
        quality -= 4
        img.save(out_path, "JPEG", quality=quality, optimize=True, subsampling=1)
    size_kb = os.path.getsize(out_path) / 1024.0
    print("Saved %s (%dx%d, %.1f KB, q=%d)" % (out_path, img.size[0], img.size[1], size_kb, quality))

    bak = os.path.join(BACKUP_DIR, SLUG + ".jpg")
    os.makedirs(os.path.dirname(bak), exist_ok=True)
    img.save(bak, "JPEG", quality=quality, optimize=True, subsampling=1)
    print("Mirrored to " + bak + " (%.1f KB)" % (os.path.getsize(bak) / 1024.0))
    return out_path


def main():
    attempt = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    if attempt not in PROMPTS:
        print("attempt must be 1, 2 or 3")
        sys.exit(2)
    load_fal_key()
    print("=== [%s] attempt %d ===" % (SLUG, attempt))
    data = generate(PROMPTS[attempt])
    process_and_save(data)
    print("DONE")


if __name__ == "__main__":
    main()
