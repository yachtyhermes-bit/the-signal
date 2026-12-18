#!/usr/bin/env python3
"""Minimal vision text-QA for article heroes. Usage: vision-check.py <img> [model]"""
import base64, json, sys, requests

IMG = sys.argv[1]
MODEL = sys.argv[2] if len(sys.argv) > 2 else "google/gemini-4-hydrogen"

key = None
for line in open("/home/chino/.hermes/.env"):
    if line.strip().startswith("OPENROUTER_API_KEY="):
        key = line.strip().split("=", 1)[1].strip().strip('"').strip("'")
if not key:
    print("ERROR: no OPENROUTER_API_KEY"); sys.exit(1)

b64 = base64.b64encode(open(IMG, "rb").read()).decode()
PROMPT = """You are a strict image QA inspector. Read ALL text visible in this image: labels, logos, signage, screens, captions, numbers, watermarks, signatures.
Then answer: is there ANY garbled, misspelled, nonsense, or AI-hallucinated text (letter soup, fake words, invented brand names, fake signatures/watermarks)?
Legitimate real brand marks on real products (DELL on a bezel, KUKA on a robot arm) are fine and NOT garbled.
Reply exactly:
PASS - <why, quoting any correct text>
or
FAIL - <the exact garbled text and where it is>
Also add one short line starting with SCENE: describing the scene."""
r = requests.post("https://openrouter.ai/api/v1/chat/completions",
    headers={"Authorization": "Bearer " + key, "Content-Type": "application/json",
             "HTTP-Referer": "https://readthesignal.net", "X-Title": "The Signal Image Check"},
    json={"model": MODEL, "messages": [{"role": "user", "content": [
        {"type": "text", "text": PROMPT},
        {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + b64}}]}],
        "max_tokens": 400},
    timeout=180)
d = r.json()
if "error" in d:
    print("ERROR:", json.dumps(d["error"])[:600]); sys.exit(2)
print(d["choices"][0]["message"]["content"].strip())
