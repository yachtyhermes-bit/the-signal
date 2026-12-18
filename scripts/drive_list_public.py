import json
import re
import urllib.request
import html

FOLDER = '13Q2mLgVRptcbOtLpPGl08VsO0qIF3rxA'
URL = f'https://drive.google.com/embeddedfolderview?id={FOLDER}#list'

req = urllib.request.Request(URL, headers={'User-Agent': 'Mozilla/5.0'})
page = urllib.request.urlopen(req, timeout=30).read().decode('utf-8', 'ignore')

rows = []
for m in re.finditer(
    r'<div class="flip-entry" id="entry-([A-Za-z0-9_-]+)".*?'
    r'flip-entry-title">([^<]+)</div>.*?'
    r'flip-entry-last-modified"><div>([^<]*)</div>',
    page,
    re.S,
):
    rows.append({'id': m.group(1), 'name': html.unescape(m.group(2)), 'mod': m.group(3).strip()})

print('entries', len(rows))
for r in rows:
    print(f"{r['mod']:>10}  {r['name']}")
json.dump(rows, open('/home/chino/thesignal/drive_inbox/manifest.json', 'w'), indent=1)
