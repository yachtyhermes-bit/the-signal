#!/usr/bin/env python3
"""Check a hero for retouch artifacts + overall quality (vision only)."""
import base64
import os
import sys

IMG = sys.argv[1]

Q = (
    "Audit this photograph as a picture editor. Answer one line each:\n"
    "1. WHAT: what is happening in the frame (subject, objects, setting)?\n"
    "2. WAFER: does the disc read as a semiconductor wafer (mirror surface, "
    "grid of device cells, rainbow diffraction, edge notch)?\n"
    "3. ARTIFACT: look at the lower-middle area of the frame (roughly x=0.5, "
    "y=0.85 to 0.9). Is there any smudge, cloned patch, blur smear, repeated "
    "texture, seam, box-shaped discontinuity or unnatural smoothness? "
    "YES/NO + describe.\n"
    "4. TEXT: any letters, digits, logos, watermark anywhere? List or NONE.\n"
    "5. GLOW: any neon, glowing lines, holograms, HUD, CGI sheen, unreal "
    "lighting? YES/NO.\n"
    "6. HANDS: any malformed hands, extra fingers, melting equipment? "
    "Describe or NONE.\n"
    "7. ASPECT/CROP: does the framing work as a wide 16:9 news hero, and is "
    "the subject clear?\n"
    "8. VERDICT: PUBLISH or REJECT, one sentence.\n"
    "9. CAPTION: a factual one-line caption for this image."
)


def load_fal_key():
    for env_path in ("/home/chino/hermes-workspace/studio-api/.env",):
        if os.path.exists(env_path):
            with open(env_path) as f:
                for line in f:
                    if line.startswith("FAL_KEY="):
                        key = line.split("=", 1)[1].strip().strip('"').strip("'")
                        os.environ["FAL_KEY"] = key
                        return key
    return os.environ.get("FAL_KEY")


def main():
    import fal_client
    load_fal_key()
    with open(IMG, "rb") as f:
        url = "data:image/jpeg;base64," + base64.b64encode(f.read()).decode()
    out = fal_client.subscribe(
        "fal-ai/any-llm/vision",
        arguments={"prompt": Q, "image_url": url, "model": "google/gemini-flash-1.5"},
    )
    print(str(out.get("output", out)).strip())


if __name__ == "__main__":
    main()
