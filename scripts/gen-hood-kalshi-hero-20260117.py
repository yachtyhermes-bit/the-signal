#!/usr/bin/env python3
"""Hero for hood-kalshi-brokerage-distribution-moat-2026 (fal flux/schnell).

Subject: Robinhood's retail brokerage under competitive/regulatory pressure as
Kalshi pushes into stock trading. Theme: a retail trading app whose customers
live on their phones; the distribution moat is now contested.

Scene: a young retail investor on a city sidewalk / in a sunlit coffee shop,
smartphone held up, screen a soft out-of-focus glow with no legible chart.
Candid documentary, shallow DOF, 35mm, real natural light.

NO text, no legible charts/numbers/tickers/logos, no data center or server
room, no neon / synthwave / geometric lines, no abstract or 3D render art.

Hard cap: 3 generations.

Usage: ATTEMPT=1 /home/chino/video-venv/bin/python3 \
         scripts/gen-hood-kalshi-hero-20260117.py
"""
import os
import sys

import requests
from PIL import Image

SLUG = os.environ.get("SLUG", "hood-kalshi-brokerage-distribution-moat-2026")
ATTEMPT = os.environ.get("ATTEMPT", "1")
OUTPUT = "/home/chino/thesignal/public/img/articles/%s.jpg" % SLUG
BACKUP = "/home/chino/thesignal/_backup_dist/img/articles/%s.jpg" % SLUG
W, H = 1536, 864
MAX_BYTES = 400_000

NO_TEXT = (
    "Absolutely no text anywhere in the image: no words, no letters, no "
    "numerals, no tickers, no prices, no percentage signs, no logos, no "
    "branding, no signage, no shop signs, no labels, no captions, no "
    "watermarks, no signatures. The phone screen is a soft blur of pale "
    "white-blue light with no readable interface, no chart, no numbers and "
    "no graphs whatsoever. The phone itself is plainly machined metal and "
    "glass with no brand name, no logo, no lettering around the camera, no "
    "model number. No branding or markings on vehicles, no taxi signage, no "
    "number plates anywhere. No data center, no server room, no server racks, "
    "no server aisle, no cable spaghetti, no computer lab. No neon, no "
    "synthwave, no glowing laser lines, no geometric patterns, no abstract "
    "digital art, no 3D render, no CGI, no illustration, no cartoon. No "
    "candlestick chart overlay, no holographic finance graphics. No "
    "recognizable real person, no celebrity. Strictly photo-realistic "
    "editorial stock photography, natural film grain, true-to-life skin "
    "texture and fabric weave."
)

PROMPTS = {
    # 1: young woman on a downtown sidewalk, golden late-afternoon light
    "1": (
        "Professional editorial stock photograph, horizontal 16:9, shot on a "
        "35mm lens wide open at f/1.8 on a full-frame camera, handheld at "
        "chest height, candid documentary framing, shallow depth of field. A "
        "young woman in her late twenties stands on a busy downtown city "
        "sidewalk in warm late-afternoon sunlight, turned three-quarters "
        "toward camera, holding a plain dark smartphone up in her right hand "
        "at chest height and looking down at it with a small absorbed, "
        "slightly pleased expression. She wears an open tan corduroy overshirt "
        "over a plain white tee, jeans, a canvas tote bag strap on her "
        "shoulder, hair loose and moving a little in the breeze. She is "
        "tack-sharp; behind her the street and the other pedestrians are "
        "thrown far out of focus into soft warm blobs of light and colour, "
        "the glass frontage of shops reduced to unreadable pale smears, a "
        "glimpse of a yellow taxi and green street trees as pure bokeh. The "
        "phone screen throws a faint cool white glow up onto her chin, the "
        "underside of her nose and her fingertips, while strong warm low sun "
        "rims her hair and shoulder from behind on camera-left, casting a "
        "long soft shadow. Real unposed body language, mid-stride weight on "
        "one hip, slight smile. Natural contrast, no HDR, gentle highlight "
        "roll-off, visible fine film grain, subtle lens vignette, "
        "true-to-life colour. " + NO_TEXT
    ),
    # 2: young man at a window counter in a sunlit coffee shop
    "2": (
        "Documentary photograph, not an illustration: shot on a 35mm lens at "
        "f/2.0 on Kodak Portra 400 colour negative film, available window "
        "light only, candid, unposed, imperfect, slight motion in the frame, "
        "horizontal 16:9, very shallow depth of field. A young man in his "
        "early thirties sits at a wooden window counter in a busy "
        "neighbourhood coffee shop on a bright morning, elbows on the "
        "counter, both hands holding an unbranded plain dark smartphone a "
        "short distance in front of his face, eyes on the screen, brow "
        "slightly furrowed in concentration, the beginning of a smile at one "
        "corner of his mouth. He wears a faded olive crewneck sweatshirt with "
        "the sleeves pushed up, a plain steel watch, short dark hair with a "
        "few stray strands, a canvas messenger bag slumped beside him. "
        "Visible real skin texture, pores, faint stubble, creases in the "
        "sweatshirt, a coffee stain on the counter. He is in sharp focus from "
        "the shoulders up. Behind and beside him the cafe dissolves into "
        "creamy out-of-focus shapes: the pale steam of an espresso machine, "
        "another customer's shoulder, hanging plants, warm wooden shelving, a "
        "barista's apron, all unrecognisable blobs of colour with nothing "
        "readable on them. Hard clean morning sun streams through the window "
        "on camera-right, laying a bright warm patch across his forearm and "
        "the counter and leaving the left side of his face in soft "
        "window-shadow fill; the phone screen adds a faint cool wash to his "
        "knuckles and chin. A half-finished flat white and a folded pair of "
        "sunglasses sit on the counter with real wear and crumbs. Relaxed, "
        "everyday, mid-gesture, caught between moments. Natural contrast, no "
        "HDR, no skin smoothing, fine film grain, gentle lens vignette, "
        "true-to-life slightly muddy colour. " + NO_TEXT
    ),
    # 3: fallback — modern retail brokerage floor, documentary
    "3": (
        "Unretouched photojournalism, shot on a Fujifilm X-T4 with a 23mm lens "
        "at f/2.0, ISO 1600, available light, handheld, slightly off-level "
        "horizon, imperfect framing with a colleague's shoulder clipping the "
        "left edge of the frame, horizontal 16:9, shallow depth of field. A "
        "modern retail brokerage trading floor on a working weekday: a long "
        "row of ordinary grey-white desks with slim monitors, a tangle of "
        "charging cables, paper cups, a scarf over a chair back, worn "
        "carpet tiles. Six or seven staff in their twenties and thirties in "
        "casual office clothes — open shirtsleeves, sweaters, headphones "
        "around necks — most of them seen from behind or in profile with "
        "faces turned away, leaning toward their screens or standing to talk "
        "across a desk with one hand on the desk edge, mid-sentence, "
        "unposed. In the near foreground the out-of-focus shoulder and back "
        "of one seated person fill the lower-left corner. On the far wall two "
        "large display panels glow with pale green and grey washes of "
        "unreadable data, defocused into soft colour with no legible shapes. "
        "Tall windows on camera-left admit flat bright overcast daylight that "
        "spills across the desks, mixed with the cooler glow of the monitors; "
        "uneven exposure, the near corner a little dark, a blown-out window "
        "highlight. Visible high-ISO luminance noise and fine colour grain in "
        "the shadows, real skin texture, creased fabric, scuffed flooring, "
        "clutter that is genuinely messy rather than styled. Neutral, "
        "slightly desaturated documentary colour, no HDR, no retouching, no "
        "shallow glamour lighting. " + NO_TEXT
    ),
}


def load_fal_key():
    for path in ("/home/chino/hermes-workspace/studio-api/.env",
                 "/home/chino/video_output/.fal_real"):
        if not os.path.exists(path):
            continue
        with open(path) as f:
            for line in f:
                if line.startswith("FAL_KEY="):
                    key = line.split("=", 1)[1].strip().strip('"').strip("'")
                    if key:
                        os.environ["FAL_KEY"] = key
                        return key
                if path.endswith(".fal_real") and line.strip():
                    raw = line.strip()
                    key = raw.split("|", 1)[1] if "|" in raw else raw
                    os.environ["FAL_KEY"] = key
                    return key
    return os.environ.get("FAL_KEY")


def generate(prompt, out_path, seed=None):
    import fal_client
    if not load_fal_key():
        print("ERROR: FAL_KEY not found")
        sys.exit(1)
    args = {
        "prompt": prompt,
        "image_size": {"width": W, "height": H},
        "num_inference_steps": 4,
        "enable_safety_checker": False,
    }
    if seed is not None:
        args["seed"] = int(seed)
    print("Generating with fal flux/schnell ...")
    result = fal_client.subscribe("fal-ai/flux/schnell", arguments=args)
    url = (result.get("images") or [{}])[0].get("url") or result.get("image")
    if not url:
        print("ERROR: no image url: %s" % result)
        sys.exit(1)
    print("Image URL: %s" % url)
    r = requests.get(url, timeout=120)
    r.raise_for_status()
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "wb") as f:
        f.write(r.content)
    img = Image.open(out_path)
    print("Downloaded %s size=%s bytes=%d" % (out_path, img.size, len(r.content)))
    return img


def save_capped(img, path):
    for q in (92, 90, 88, 86, 84, 82, 80, 78, 76):
        img.save(path, "JPEG", quality=q, optimize=True, progressive=True)
        size = os.path.getsize(path)
        if size <= MAX_BYTES:
            print("Saved %s q=%d bytes=%d" % (path, q, size))
            return size
    print("WARN: %s still %d bytes" % (path, os.path.getsize(path)))
    return os.path.getsize(path)


def main():
    if ATTEMPT not in PROMPTS:
        print("ERROR: no prompt for ATTEMPT=%s" % ATTEMPT)
        sys.exit(1)
    prompt = PROMPTS[ATTEMPT]
    print("SLUG=%s ATTEMPT=%s" % (SLUG, ATTEMPT))
    img = generate(prompt, OUTPUT, os.environ.get("SEED") or None)
    if img.size != (W, H):
        img = img.resize((W, H), Image.LANCZOS)
    img = img.convert("RGB")
    save_capped(img, OUTPUT)
    os.makedirs(os.path.dirname(BACKUP), exist_ok=True)
    save_capped(img, BACKUP)
    print("VERIFY %s dims=%dx%d bytes=%d" % (OUTPUT, W, H, os.path.getsize(OUTPUT)))


if __name__ == "__main__":
    main()
