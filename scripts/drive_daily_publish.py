#!/usr/bin/env python3
"""Daily: publish the newest unpublished article from the Signal Articles Drive folder.

Flow: list public folder -> newest PUBLISH-format markdown whose slug is not in
articles/posts -> download md + hero -> drive_publish.py --write --upload ->
build + deploy to Vercel -> verify the live URL.

Usage:
  python3 scripts/drive_daily_publish.py            # publish + deploy
  python3 scripts/drive_daily_publish.py --dry-run  # report what it would do
"""
import argparse
import html
import json
import os
import re
import subprocess
import sys
import urllib.request
from datetime import datetime, timezone

REPO = '/home/chino/thesignal'
INBOX = os.path.join(REPO, 'drive_inbox')
POSTS = os.path.join(REPO, 'articles', 'posts')
FOLDER = '13Q2mLgVRptcbOtLpPGl08VsO0qIF3rxA'
LIST_URL = f'https://drive.google.com/embeddedfolderview?id={FOLDER}#list'
DL = 'https://drive.usercontent.google.com/download?id={id}&export=download&confirm=t'
PY = sys.executable if 'python' in sys.executable else '/home/chino/video-venv/bin/python3'


def fetch(url, binary=False, timeout=90):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    data = urllib.request.urlopen(req, timeout=timeout).read()
    return data if binary else data.decode('utf-8', 'ignore')


def listing():
    page = fetch(LIST_URL)
    rows = []
    for m in re.finditer(
        r'<div class="flip-entry" id="entry-([A-Za-z0-9_-]+)".*?'
        r'flip-entry-title">([^<]+)</div>.*?'
        r'flip-entry-last-modified"><div>([^<]*)</div>',
        page, re.S,
    ):
        rows.append({'id': m.group(1), 'name': html.unescape(m.group(2)), 'mod': m.group(3).strip()})
    return rows


def sort_key(mod):
    """'5:13 am' = today, 'Oct 20' = this year, 'Sep 19, 2025' = explicit year."""
    now = datetime.now()
    mod = mod.replace('\u202f', ' ').strip()
    for fmt in ('%I:%M %p',):
        try:
            t = datetime.strptime(mod, fmt)
            return datetime(now.year, now.month, now.day, t.hour, t.minute)
        except ValueError:
            pass
    for fmt in ('%b %d', '%b %d, %Y'):
        try:
            d = datetime.strptime(mod, fmt)
            if d.year == 1900:
                d = d.replace(year=now.year)
            return d
        except ValueError:
            pass
    return datetime(1970, 1, 1)


def slug_of(md_text):
    m = re.search(r'\*\*Slug:\*\*\s*(\S+)', md_text)
    return m.group(1).strip() if m else None


def hero_name_for(md_text, entries, ticker, slug, used_stems=None):
    """Pick the hero that belongs to THIS slug.

    Order: explicit "## Hero image" filename in the draft -> exact slug stem ->
    slug prefix -> ticker match scored by token overlap with the slug (>=2
    shared words). Never fall back to an arbitrary ticker file: an old hero
    from the same ticker is worse than no publication.
    """
    sec = re.search(r'##\s*Hero image\s*\n+(.*)', md_text, re.S)
    if sec:
        m = re.search(r'([A-Za-z0-9._-]+\.(?:jpg|jpeg|png|webp))', sec.group(1))
        if m:
            name = m.group(1)
            for e in entries:
                if e['name'] == name:
                    return e

    def norm(x):
        return re.sub(r'[^a-z0-9]', '', x.lower())

    def stem(e):
        base = norm(os.path.splitext(e['name'])[0])
        return base[:-4] if base.endswith('hero') else base

    exts = ('.jpg', '.jpeg', '.png', '.webp')
    imgs = [e for e in entries if e['name'].lower().endswith(exts)]
    if used_stems:
        imgs = [e for e in imgs if stem(e) not in used_stems]
    nslug = norm(slug)

    for e in imgs:
        if stem(e) == nslug:
            return e
    for e in imgs:
        if stem(e).startswith(nslug):
            return e

    slug_tokens = set(t for t in slug.lower().split('-') if t)

    def overlap(e):
        toks = set(re.split(r'[-_.\s]+', os.path.splitext(e['name'])[0].lower()))
        return len(toks & slug_tokens)

    cands = [e for e in imgs if ticker and ticker.lower() in norm(e['name'])]
    if cands:
        best = max(cands, key=overlap)
        if overlap(best) >= 2:
            return best
    return None


def run(cmd, cwd=REPO, timeout=900):
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout)
    return p.returncode, (p.stdout or '') + (p.stderr or '')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--date', default=None)
    a = ap.parse_args()

    entries = listing()
    mds = [e for e in entries if e['name'].lower().endswith('.md')]
    mds.sort(key=lambda e: sort_key(e['mod']), reverse=True)

    os.makedirs(INBOX, exist_ok=True)
    candidates = []
    already = []
    skipped_old_format = []

    for e in mds:
        raw = fetch(DL.format(id=e['id']))
        if '**Slug:**' not in raw:
            skipped_old_format.append(e['name'])
            continue
        slug = slug_of(raw)
        if not slug:
            continue
        if os.path.exists(os.path.join(POSTS, f'{slug}.json')):
            already.append(slug)
            continue
        candidates.append({'entry': e, 'text': raw, 'slug': slug})

    print('folder md files:', len(mds), '| published:', already, '| old-format:', skipped_old_format)
    if not candidates:
        print('NOTHING NEW — no unpublished PUBLISH-format markdown in the folder')
        return 0

    pick = candidates[0]
    md = pick['text']
    slug = pick['slug']
    ticker = (re.search(r'\*\*Ticker:\*\*\s*(\S+)', md) or [None, ''])[1]
    title = (re.search(r'\*\*Title:\*\*\s*(.+)', md) or [None, ''])[1].strip()
    print(f"newest unpublished: {pick['entry']['name']} (modified {pick['entry']['mod']}) -> slug {slug}")

    used_stems = set()
    for fn in os.listdir(POSTS):
        if not fn.endswith('.json'):
            continue
        try:
            d = json.load(open(os.path.join(POSTS, fn)))
            src = (d.get('image') or {}).get('src', '')
            if src:
                used_stems.add(re.sub(r'[^a-z0-9]', '', os.path.splitext(os.path.basename(src))[0].lower()))
        except Exception:
            pass
    hero = hero_name_for(md, entries, ticker, slug, used_stems)
    if not hero:
        print('HERO NOT FOUND — aborting, nothing published')
        return 3
    print('hero:', hero['name'])

    md_path = os.path.join(INBOX, f'{slug}.md')
    hero_path = os.path.join(INBOX, hero['name'])
    with open(md_path, 'w', encoding='utf-8') as fh:
        fh.write(md)
    with open(hero_path, 'wb') as fh:
        fh.write(fetch(DL.format(id=hero['id']), binary=True))

    if a.dry_run:
        print('dry run — would publish', slug)
        return 0

    cmd = [PY, 'scripts/drive_publish.py', '--md', md_path, '--hero', hero_path,
           '--write', '--upload',
           '--tags', f"{ticker.lower() if ticker else ''},{slug}",
           '--alt', f"Editorial image for '{title}'."]
    if a.date:
        cmd += ['--date', a.date]
    rc, out = run(cmd)
    print(out[-1200:])
    if rc != 0:
        print('PUBLISH FAILED rc', rc)
        return rc

    rc, out = run(['node', 'build.js'], timeout=900)
    if rc != 0:
        print('BUILD FAILED', out[-1500:])
        return rc

    run(['rm', '-rf', '/tmp/vercel-deploy'])
    run(['cp', '-r', 'dist', '/tmp/vercel-deploy'])
    for f in ('.vercel', 'vercel.json'):
        run(['cp', '-r', f, '/tmp/vercel-deploy/'])
    rc, out = run(['npx', '--yes', 'vercel', '--prod', '--yes', '--archive=tgz'], cwd='/tmp/vercel-deploy', timeout=1200)
    if rc != 0:
        print('DEPLOY FAILED', out[-1500:])
        return rc

    url = f'https://readthesignal.net/article/{slug}/'
    code = '000'
    for _ in range(8):
        rc2, out2 = run(['curl', '-s', '-o', '/dev/null', '-w', '%{http_code}', f'{url}?cb={int(datetime.now().timestamp())}'])
        code = out2.strip()[-3:]
        if code == '200':
            break
        import time
        time.sleep(10)
    print(f'LIVE {code} {url}')
    return 0 if code == '200' else 4


if __name__ == '__main__':
    sys.exit(main())
