#!/usr/bin/env python3
"""Detailed vision QA for the nbis export-license hero."""
import base64
import os
import sys

sys.path.insert(0, "/home/chino/thesignal/scripts")

IMG = sys.argv[1]

Q = (
    "You are a photo editor reviewing a news hero image. Answer in 5 short lines, no preamble:\n"
    "1) REALISM: is this an actual photograph or does it look AI-generated / CGI / digital art? Name any visual artifacts.\n"
    "2) LIGHT: describe time of day and colour of the sky.\n"
    "3) ELEMENTS: which of these are present - snow on ground, birch trees, transmission pylons/power lines, "
    "rooftop cooling units, a large modern data-center building?\n"
    "4) COMPOSITION: is there clean open space (sky or snow) for overlay text, and where?\n"
    "5) PROBLEMS: any gibberish, distorted structures, melting objects, duplicated pylons, odd lens artifacts?"
)


def load_key():
    p = "/home/chino/hermes-workspace/studio-api/.env"
    with open(p) as f:
        for line in f:
            if line.startswith("FAL_KEY="):
                os.environ["FAL_KEY"] = line.split("=", 1)[1].strip().strip('"').strip("'")
                return


def main():
    import fal_client
    load_key()
    with open(IMG, "rb") as f:
        url = "data:image/jpeg;base64," + base64.b64encode(f.read()).decode()
    out = fal_client.subscribe(
        "fal-ai/any-llm/vision",
        arguments={"prompt": Q, "image_url": url, "model": "google/gemini-flash-1.5"},
    )
    print(str(out.get("output", out)).strip())


if __name__ == "__main__":
    main()
