#!/usr/bin/env python3
"""Hero QA via direct Gemini API (OpenRouter image models are guardrail-blocked)."""
import base64
import json
import sys

import requests

KEY_PATH = '/home/chino/video_output/.gemini_key'
MODELS = ['gemini-2.5-flash', 'gemini-2.0-flash']

IMG = sys.argv[1]
PROMPT_FILE = sys.argv[2] if len(sys.argv) > 2 else None

DEFAULT_PROMPT = """You are a strict art-director QA inspector. Examine this illustration and answer four questions, then give a verdict.

(A) SUBJECT: The intended scene is a warehouse-scale defense engineering workshop: a black cylindrical cryogenic quantum-computer enclosure (a dilution-refrigerator housing) on a steel frame at centre, engineers at drafting tables with blueprints, a disassembled radar antenna dish section, olive-drab crates, corrugated steel wall, overhead gantry crane rails, chalk marks on a concrete floor. Does the image actually show a workshop containing BOTH a quantum cryostat AND defense/hardware engineering clutter? Or is it generic (empty data hall, server aisle, clean office, abstract shapes)? Rate: STRONG / WEAK / WRONG. Say what is actually in frame, left to right.

(B) TEXT: List every piece of text/lettering you can see (signs, labels, screens, plates, stencils, captions, numbers, signatures). Distinguish readable words from garbled letter-soup. Then say: CLEAN (no lettering at all) / TOLERABLE (tiny illegible marks not reading as words) / FAIL (any garbled word, caption, signature or invented brand text is legible).

(C) ARTIFACTS: Is there an artist signature, scrawl, watermark, drawn border/frame, or white unprinted margin in the bottom corners or along any edge? Answer YES/NO and say exactly where and what it looks like.

(D) STYLE: Is it genuinely hand-inked fine-liner linework with cross-hatching plus flat watercolour wash (grey / cream / burnt orange / dusty blue) on a painted dark ground? Or does it read as a photo, 3D render, digital painting, or neon/synthwave? Say which.

Finish with one line: VERDICT: KEEP or VERDICT: REGENERATE - <single most important reason>."""

PROMPT = open(PROMPT_FILE).read() if PROMPT_FILE else DEFAULT_PROMPT
b64 = base64.b64encode(open(IMG, 'rb').read()).decode()
key = open(KEY_PATH).read().strip().split('\n')[0].strip()

last = None
for model in MODELS:
    url = ('https://generativelanguage.googleapis.com/v1beta/models/'
           f'{model}:generateContent')
    try:
        r = requests.post(
            url,
            headers={'x-goog-api-key': key, 'Content-Type': 'application/json'},
            json={'contents': [{'parts': [
                {'text': PROMPT},
                {'inline_data': {'mime_type': 'image/jpeg', 'data': b64}},
            ]}]},
            timeout=180,
        )
        j = r.json()
        out = j['candidates'][0]['content']['parts'][0]['text'].strip()
    except Exception as e:  # noqa: BLE001
        last = f'{model} -> {e}: {str(r.text)[:200] if "r" in dir() else ""}'
        print(f'  [warn] {last}')
        continue
    print(f'MODEL={model}')
    print(out)
    sys.exit(0)

sys.exit(f'ALL MODELS FAILED. Last: {last}')
