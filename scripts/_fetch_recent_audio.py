import json
import os
import sys
import urllib.parse
import urllib.request

ENV = '/home/chino/thesignal/.dev.vars'
OUT = '/home/chino/thesignal/public/audio/downloads'
SLUGS = [
    'cls-ai-switch-share-odm-discount-2026',
    'nvda-leopold-cuda-moat',
    'qspc-quantum-space-orbital-transfer-backlog-2026',
    'ant-anthropic-frontier-model-delay-2026',
]

creds = {}
for line in open(ENV, encoding='utf-8', errors='ignore'):
    line = line.strip()
    if not line or line.startswith('#') or '=' not in line:
        continue
    k, v = line.split('=', 1)
    creds[k.strip()] = v.strip().strip('"').strip("'")

acct = creds.get('CF_ACCOUNT_ID') or creds.get('CLOUDFLARE_ACCOUNT_ID')
tok = creds.get('CF_API_TOKEN') or creds.get('CLOUDFLARE_API_TOKEN')
print('creds:', 'acct ok' if acct else 'acct MISSING', '|', 'token ok' if tok else 'token MISSING')
if not (acct and tok):
    sys.exit(1)

os.makedirs(OUT, exist_ok=True)
for slug in SLUGS:
    got = False
    for key in (f'v2/{slug}.mp3', f'{slug}.mp3'):
        url = (f'https://api.cloudflare.com/client/v4/accounts/{acct}/r2/buckets/'
               f'the-signal-audio/objects/{urllib.parse.quote(key)}')
        req = urllib.request.Request(url, headers={'Authorization': f'Bearer {tok}'})
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                body = r.read()
                ctype = r.headers.get('Content-Type', '')
            if len(body) > 10000 and 'json' not in ctype:
                path = os.path.join(OUT, f'{slug}.mp3')
                open(path, 'wb').write(body)
                print(f'{slug}: {len(body):,} bytes ({key})')
                got = True
                break
            print(f'{slug}: {key} -> {len(body)} bytes ctype={ctype}')
        except urllib.error.HTTPError as e:
            print(f'{slug}: {key} -> HTTP {e.code}')
        except Exception as e:
            print(f'{slug}: {key} -> {type(e).__name__}: {e}')
    if not got:
        print(f'{slug}: NO AUDIO FOUND')
