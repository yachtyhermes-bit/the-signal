#!/usr/bin/env python3
"""Two-image comparison QA (gemini via openrouter)."""
import base64, json, os, sys, urllib.request

A, B = sys.argv[1], sys.argv[2]
QUESTION = sys.argv[3] if len(sys.argv) > 3 else "Which is better?"

key = None
for p in ["/home/chino/.hermes/profiles/yachty/.env", "/home/chino/thesignal/.env"]:
    if os.path.exists(p):
        for line in open(p):
            if line.strip().startswith("OPENROUTER_API_KEY="):
                key = line.split("=", 1)[1].strip().strip('"').strip("'")
                if key:
                    break
    if key:
        break
if not key:
    print("NO_KEY"); sys.exit(1)

def block(path, label):
    b64 = base64.b64encode(open(path, "rb").read()).decode()
    return [
        {"type": "text", "text": label},
        {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + b64}},
    ]

content = [{"type": "text", "text": QUESTION}]
content += block(A, "IMAGE A:")
content += block(B, "IMAGE B:")

payload = {"model": "google/gemini-2.5-flash",
           "messages": [{"role": "user", "content": content}],
           "max_tokens": 700}
req = urllib.request.Request(
    "https://openrouter.ai/api/v1/chat/completions",
    data=json.dumps(payload).encode(),
    headers={"Content-Type": "application/json",
             "Authorization": "Bearer " + key,
             "HTTP-Referer": "https://readthesignal.net",
             "X-Title": "The Signal Hero QA"})
try:
    j = json.load(urllib.request.urlopen(req, timeout=240))
    print(j["choices"][0]["message"]["content"].strip())
except Exception as e:
    body = getattr(e, "read", lambda: b"")()
    print("ERR", e, body[:400].decode(errors="replace"))
