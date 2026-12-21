#!/usr/bin/env python3
import base64, json, sys, requests

KEY = open("/home/chino/video_output/.gemini_key").read().strip()
PROMPT = """You are an image QA inspector for a news site using hand-inked + watercolour technical illustrations.
Answer EXACTLY in this format, nothing else:

TEXT: <YES/NO> - <exact text/letters/numbers/logo you can read, or "none">
SIGNATURE: <YES/NO> - any artist signature, scrawl, watermark or credit in a corner?
BORDER: <YES/NO> - white margin, blank paper edge or drawn frame around the image?
FULLBLEED: <YES/NO> - image fills the whole frame edge to edge?
STYLE: <ink-line+watercolour illustration, photo, 3D render, or other (+1 line)>
SUBJECT: <one sentence on what is actually depicted>
COMPOSITION: <one sentence: focal object, clarity, whether it reads at a glance>
ASPECT: <describe whether the frame looks 16:9 widescreen>"""


def main(path):
    b64 = base64.b64encode(open(path, "rb").read()).decode()
    payload = {
        "contents": [{"parts": [{"text": PROMPT}, {"inline_data": {"mime_type": "image/jpeg", "data": b64}}]}],
        "generationConfig": {"temperature": 0, "maxOutputTokens": 700, "thinkingConfig": {"thinkingBudget": 0}},
    }
    for model in ("gemini-2.5-flash", "gemini-2.0-flash"):
        r = requests.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
            headers={"x-goog-api-key": KEY, "Content-Type": "application/json"},
            data=json.dumps(payload), timeout=180)
        if r.status_code == 200:
            print("MODEL", model)
            print(r.json()["candidates"][0]["content"]["parts"][0]["text"].strip())
            return
        print("warn", model, r.status_code, r.text[:160])


if __name__ == "__main__":
    main(sys.argv[1])
