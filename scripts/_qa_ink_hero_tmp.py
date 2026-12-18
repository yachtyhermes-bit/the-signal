#!/usr/bin/env python3
"""Hero QA for the ink+watercolour lane: subject / text / signature / style."""
import base64
import json
import sys

import requests

IMG = sys.argv[1]
MODELS = sys.argv[2:] or [
    'anthropic/claude-haiku-5.5',
    'openai/gpt-6.2-sol',
    'qwen/qwen4-max',
    'z-ai/glm-5.4',
]

key = None
for line in open('/home/chino/.hermes/.env'):
    if line.strip().startswith('OPENROUTER_API_KEY='):
        key = line.strip().split('=', 1)[1].strip().strip('"').strip("'")
if not key:
    sys.exit('ERROR: no OPENROUTER_API_KEY')

b64 = base64.b64encode(open(IMG, 'rb').read()).decode()

PROMPT = """You are a strict art-director QA inspector. Examine this illustration and answer four questions, then give a verdict.

(A) SUBJECT: The intended scene is a warehouse-scale defense engineering workshop: a black cylindrical cryogenic quantum-computer enclosure (a dilution-refrigerator housing) on a steel frame at centre, engineers at drafting tables with blueprints, a disassembled radar antenna dish section, olive-drab crates, corrugated steel wall, overhead gantry crane rails, chalk marks on a concrete floor. Does the image actually show a workshop containing BOTH a quantum cryostat AND defense/hardware engineering clutter? Or is it generic (empty data hall, server aisle, clean office, abstract shapes)? Rate: STRONG / WEAK / WRONG.

(B) TEXT: List every piece of text/lettering you can see (signs, labels, screens, plates, stencils, captions, numbers). Distinguish readable words from garbled letter-soup. Then say: CLEAN (no lettering at all) / TOLERABLE (tiny illegible marks not reading as words) / FAIL (any garbled word, caption or invented brand text is legible).

(C) ARTIFACTS: Is there an artist signature, scrawl, watermark, drawn border/frame, or white unprinted margin in the bottom corners or along any edge? Answer YES/NO and say where.

(D) STYLE: Is it genuinely hand-inked fine-liner linework with cross-hatching plus flat watercolour wash (grey / cream / burnt orange / dusty blue) on a painted dark ground? Or does it read as a photo, 3D render, digital painting, or neon/synthwave? Say which.

Finish with one line: VERDICT: KEEP or VERDICT: REGENERATE - <single most important reason>."""

last = None
for model in MODELS:
    try:
        r = requests.post(
            'https://openrouter.ai/api/v1/chat/completions',
            headers={
                'Authorization': 'Bearer ' + key,
                'Content-Type': 'application/json',
                'HTTP-Referer': 'https://readthesignal.net',
                'X-Title': 'The Signal Hero QA',
            },
            json={
                'model': model,
                'messages': [{'role': 'user', 'content': [
                    {'type': 'text', 'text': PROMPT},
                    {'type': 'image_url', 'image_url': {'url': 'data:image/jpeg;base64,' + b64}},
                ]}],
                'max_tokens': 900,
            },
            timeout=180,
        )
        d = r.json()
    except Exception as e:  # noqa: BLE001
        last = f'{model} -> EXC {e}'
        print(f'  [warn] {last}')
        continue
    if 'error' in d:
        last = f"{model} -> {json.dumps(d['error'])[:200]}"
        print(f'  [warn] {last}')
        continue
    try:
        out = d['choices'][0]['message']['content'].strip()
    except Exception as e:  # noqa: BLE001
        last = f'{model} -> PARSE {e}'
        print(f'  [warn] {last}')
        continue
    print(f'MODEL={model}')
    print(out)
    sys.exit(0)

sys.exit(f'ALL MODELS FAILED. Last: {last}')
