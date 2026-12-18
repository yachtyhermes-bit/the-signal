#!/usr/bin/env python3
"""Generate hero for avav-940m-idiq-funded-award-2026 (fal flux/schnell).

Subject: AeroVironment (AVAV) — small tactical drones and tube-launched
loitering munitions (Switchblade-class).

Scene chosen: A LAUNCH ON A DESERT TRAINING RANGE AT GOLDEN HOUR, not a data
center, not an office, not a chart.

  ATTEMPT 1 — soldier in silhouette launching a tube-launched loitering
  munition from a shoulder launcher, munition just clear of the tube, smoke
  trail, propeller blurred, dust, low warm sun, shallow depth of field.
  ATTEMPT 2 — tighter, munition in flight with wings deployed, silhouette
  launcher still in soft focus foreground.
  ATTEMPT 3 — wider range view, launcher kneeling in silhouette, munition
  arcing away, big dusty sky.

No gore, no casualties, no bodies, no identifiable faces (silhouette / back
of head only). No text, logos, insignia, unit patches, flags, watermarks.

HARD CAP: 3 fal flux/schnell generations total (ATTEMPT 1-3). Never a 4th.

Usage: ATTEMPT=1 /home/chino/video-venv/bin/python3 \
    scripts/gen-avav-940m-idiq-hero-20261110.py
"""
import os
import shutil
import sys
import requests
from PIL import Image

SLUG = os.environ.get("SLUG", "avav-940m-idiq-funded-award-2026")
ATTEMPT = os.environ.get("ATTEMPT", "1")
OUTPUT = f"/home/chino/thesignal/public/img/articles/{SLUG}.jpg"
BACKUP = f"/home/chino/thesignal/_backup_dist/img/articles/{SLUG}.jpg"
W, H = 1536, 864
FINAL_W, FINAL_H = 1536, 864
MAX_BYTES = 480000

NO_TEXT = (
    "The scene is completely free of any writing: no text, no letters, no "
    "numbers, no words, no signage, no labels, no stickers, no decals, no "
    "printed markings, no stencilled serial numbers, no unit patches, no "
    "insignia, no flags, no rank tabs, no name tapes, no brand names, no "
    "logos, no watermark, no captions, no legible writing of any kind "
    "anywhere. No illustration, no digital art, no cartoon, no 3D render, no "
    "CGI, no video-game screenshot, no neon, no lens flares, no glowing "
    "geometric lines, no HUD graphics, no abstract digital patterns, no "
    "charts, no graphs. Nothing violent: no blood, no wounds, no casualties, "
    "no bodies, no destroyed vehicles, no explosions hitting anything, no "
    "identifiable human faces. Not a data-center hallway, no server aisle, no "
    "server racks, no blinking lights, no office interior."
)

PROMPTS = {
    "1": (
        "Photo-realistic editorial documentary photograph, shot on a full-frame "
        "camera with a 70-200mm lens at f/2.8, real available golden-hour "
        "daylight, not a render and not CGI: a lone soldier on a dusty desert "
        "training range fires a tube-launched loitering munition from a "
        "shoulder-mounted launcher. The soldier stands side-on and slightly "
        "away from camera, rendered as a dark backlit silhouette rimmed with "
        "warm low sun, wearing a combat helmet, plate carrier and slung "
        "pack; the face is turned away and completely unreadable in shadow. "
        "The launcher is a plain matte olive-grey fibreglass tube braced on "
        "the shoulder, the rear cap blown clear, a thin scrim of white-grey "
        "propellant smoke still curling out of the muzzle and drifting to the "
        "right. Just above and ahead of the tube, in sharp focus, the "
        "munition itself is a small slim grey airframe about a metre long, "
        "thin pop-out wings half deployed, a blurred spinning two-blade "
        "propeller disc at the tail, catching a hot orange highlight along "
        "its upper edge. Fine ochre dust hangs in the air around the "
        "launcher's boots and along the firing line. Behind, softly out of "
        "focus, dry scrub, a low berm of dug earth and a distant pale "
        "ridgeline under a wide terracotta and dusty-blue evening sky. Low "
        "warm sun from the left at about fifteen degrees, long shadows "
        "stretching right, real atmospheric haze. Shallow depth of field: the "
        "munition and the smoke are razor sharp, the soldier's silhouette "
        "softens, the range melts into bokeh. Real optical lens blur, natural "
        "sensor noise, fine film grain, subtle vignette, tactile matte "
        "composite and dusty fabric texture, slightly off-centre casual "
        "framing, no plastic CGI sheen, no perfect symmetry. Photorealistic, "
        "extremely high detail, authentic editorial stock photography, 16:9 "
        "landscape composition, wide horizontal framing. " + NO_TEXT
    ),
    "2": (
        "Photo-realistic editorial documentary photograph, shot on a full-frame "
        "camera with a 300mm lens at f/4, shutter frozen at 1/2000s, real "
        "available golden-hour light, photojournalism straight out of the "
        "camera with honest grain and no retouching: a small tube-launched "
        "loitering munition in flight a few metres past the shoulder launcher "
        "that fired it. In the near foreground, occupying the lower-left "
        "corner and thrown far out of focus, the rim of the still-smoking "
        "launch tube fills the frame edge so nothing is empty. The "
        "munition is the sharp subject, centred slightly left of frame: a slim "
        "matte grey cylindrical airframe about a metre long with a rounded "
        "nose, four thin swept wings snapped out, a two-blade propeller at the "
        "tail spinning into a soft translucent disc, faint heat shimmer in the "
        "air behind it, a thin twisting ribbon of pale smoke trailing back to "
        "the launcher. Below and behind, thrown heavily out of focus, the dark "
        "backlit silhouette of the soldier who fired it, shoulder still up, "
        "helmet and pack forming a simple dark shape against the sky, face "
        "turned away and not visible. A haze of ochre dust drifts across the "
        "lower third of the frame, backlit and glowing. Far background is pure "
        "soft bokeh: dry desert scrub, a pale ridgeline, a wide terracotta "
        "sky with thin high cloud, warm low sun from the left. Very shallow "
        "depth of field, real optical lens blur, natural sensor noise, fine "
        "film grain, slight chromatic aberration at the frame edges, subtle "
        "vignette, genuine matte metal and dusty air texture, casual "
        "off-centre framing. Photorealistic, extremely high detail, "
        "professional editorial stock photography, 16:9 landscape composition. "
        + NO_TEXT
    ),
    "3": (
        "Photo-realistic editorial documentary photograph, shot on a full-frame "
        "camera with a 35mm lens at f/4.5, handheld, 1/500s, shot at ISO 400, "
        "real overcast-to-golden evening daylight, an ordinary unglamorous "
        "documentary frame grabbed by a range photographer rather than a "
        "cinematic set-up: a dusty military training range late in the day, "
        "the horizon tilted a degree or two. In the left third, small in the "
        "frame and seen from behind, a soldier in a firing stance with a "
        "shoulder-supported matt olive-grey launch tube, backlit by the low "
        "sun so the figure reads as a dark shape with a helmet and pack, no "
        "face visible, a little dust kicked up around the boots. From the "
        "tube a thin ragged line of pale grey smoke arcs up and away to the "
        "right, ending in a small dark munition shape climbing against the "
        "sky, wings out, its propeller a faint blurred disc. The range floor "
        "is flat cracked earth and gravel with sparse dry scrub, wheel ruts, "
        "a few spent cardboard tubes and scattered debris, lit flat and "
        "ochre, dust hanging in horizontal streaks. Distant low hills, a "
        "plain wooden range marker post and a barely visible utility pole "
        "sit far off in haze. Muted terracotta, khaki and dusty blue palette, "
        "slightly underexposed shadows, real atmospheric perspective, no "
        "dramatic god-rays. Mid-ground smoke trail and munition sharp, the "
        "foreground gravel slightly soft, the far hills soft. Real optical "
        "lens blur, natural sensor noise, visible film grain, slight "
        "chromatic fringing on the high-contrast edges, a faint dust smudge "
        "in one corner of the frame, slightly off-centre casual framing, no "
        "plastic CGI sheen, no polished advertising look. Photorealistic, "
        "authentic editorial news photography, 16:9 landscape composition, "
        "wide horizontal framing. " + NO_TEXT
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
        print(f"  seed={seed}")
    result = fal_client.subscribe("fal-ai/flux/schnell", arguments=args)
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


def main():
    if ATTEMPT not in PROMPTS:
        print(f"ERROR: no prompt for ATTEMPT={ATTEMPT} (hard cap: 1-3)")
        sys.exit(1)
    prompt = PROMPTS[ATTEMPT]
    print(f"SLUG={SLUG} ATTEMPT={ATTEMPT}")
    img = generate(prompt, OUTPUT)
    img = crop_to_16x9(img).convert("RGB")
    quality = 92
    img.save(OUTPUT, "JPEG", quality=quality, optimize=True)
    size = os.path.getsize(OUTPUT)
    while size > MAX_BYTES and quality > 60:
        quality -= 4
        img.save(OUTPUT, "JPEG", quality=quality, optimize=True)
        size = os.path.getsize(OUTPUT)
    print(f"Saved final hero: {OUTPUT}  dimensions={img.size}  bytes={size}  q={quality}")
    os.makedirs(os.path.dirname(BACKUP), exist_ok=True)
    shutil.copy(OUTPUT, BACKUP)
    print(f"Mirrored to {BACKUP}")


if __name__ == "__main__":
    main()
