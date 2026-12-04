#!/usr/bin/env python3
"""Publish every new Drive drop with a single build + deploy.

Lists the shared drop folder (Drive API when the service account has it enabled,
otherwise the public folder view), pairs each draft with its hero image,
skips anything already published, then runs one deploy at the end.

    python scripts/drive_batch_publish.py --dry-run
    python scripts/drive_batch_publish.py --deploy
"""
import argparse
import html
import json
import os
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FOLDER_ID = '13Q2mLgVRptcbOtLpPGl08VsO0qIF3rxA'
SA_FILE = ROOT / '.credentials' / 'the-signal-analytics.json'
INBOX = ROOT / 'drive_inbox'
POSTS = ROOT / 'articles/posts'
IMG_EXT = {'.jpg', '.jpeg', '.png', '.webp', '.gif'}
DL_UA = {'User-Agent': 'Mozilla/5.0'}

sys.path.insert(0, str(ROOT / 'scripts'))
from drive_publish import parse  # noqa: E402


_TOKEN = {'value': None, 'tried': False}


def api_token():
    """Cached Drive read-only token, or None when the API is not usable."""
    if _TOKEN['tried']:
        return _TOKEN['value']
    _TOKEN['tried'] = True
    try:
        from google.auth.transport.requests import Request
        from google.oauth2 import service_account
        if not SA_FILE.exists():
            return None
        creds = service_account.Credentials.from_service_account_file(
            str(SA_FILE), scopes=['https://www.googleapis.com/auth/drive.readonly'])
        creds.refresh(Request())
        _TOKEN['value'] = creds.token
    except Exception:
        _TOKEN['value'] = None
    return _TOKEN['value']


def api_list():
    """Drive API v3 listing. Returns None when the API or sharing is not set up."""
    try:
        import requests
    except ImportError:
        return None
    token = api_token()
    if not token:
        return None
    try:
        out, page = [], None
        while True:
            params = {
                'q': f"'{FOLDER_ID}' in parents and trashed=false",
                'fields': 'nextPageToken,files(id,name,mimeType,size,modifiedTime)',
                'pageSize': 200,
                'orderBy': 'modifiedTime desc',
            }
            if page:
                params['pageToken'] = page
            r = requests.get('https://www.googleapis.com/drive/v3/files', params=params,
                             headers={'Authorization': f'Bearer {token}'}, timeout=30)
            if r.status_code != 200:
                return None
            data = r.json()
            out += data.get('files', [])
            page = data.get('nextPageToken')
            if not page:
                return out
    except Exception:
        return None


def scrape_list():
    """Public folder listing (no credentials needed)."""
    url = f'https://drive.google.com/embeddedfolderview?id={FOLDER_ID}#list'
    with urllib.request.urlopen(urllib.request.Request(url, headers=DL_UA), timeout=30) as f:
        page = f.read().decode('utf-8', 'ignore')
    out = []
    for fid, name, modified in re.findall(
            r'<div class="flip-entry" id="entry-([^"]+)".*?'
            r'flip-entry-title">(.*?)</div>.*?'
            r'flip-entry-last-modified"><div>(.*?)</div>', page, re.S):
        out.append({'id': fid, 'name': html.unescape(name).strip(),
                    'modifiedTime': modified.strip()})
    return out


def listing():
    files = api_list()
    src = 'drive api'
    if files is None:
        files = scrape_list()
        src = 'public folder view'
        print('  (Drive API unavailable — to switch: enable drive.googleapis.com in project '
              '694822493223 and share the folder with the-signal@the-signal-analytics.iam.gserviceaccount.com)')
    print(f'listing: {len(files)} files via {src}')
    return files


def download(fid, name, dest):
    dest.parent.mkdir(parents=True, exist_ok=True)
    token = api_token()
    if token:
        try:
            import requests
            r = requests.get(f'https://www.googleapis.com/drive/v3/files/{fid}',
                             params={'alt': 'media'},
                             headers={'Authorization': f'Bearer {token}'}, timeout=180)
            if r.status_code == 200 and r.content:
                dest.write_bytes(r.content)
                return len(r.content)
        except Exception:
            pass
    url = f'https://drive.google.com/uc?export=download&id={fid}'
    req = urllib.request.Request(url, headers=DL_UA)
    with urllib.request.urlopen(req, timeout=120) as r:
        blob = r.read()
        ctype = r.headers.get('Content-Type', '')
    if blob[:15].lower().startswith(b'<!doctype html') or 'text/html' in ctype:
        token = re.search(rb'confirm=([0-9A-Za-z_\-]+)', blob)
        if not token:
            raise RuntimeError(f'blocked download for {name}')
        url = f'{url}&confirm={token.group(1).decode()}'
        with urllib.request.urlopen(urllib.request.Request(url, headers=DL_UA), timeout=120) as r:
            blob = r.read()
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(blob)
    return len(blob)


def hero_rank(name, slug):
    """Prefer the newest curated cartoon, then plain hero art."""
    low = name.lower()
    order = ['cartoon-hero-v2', 'cartoon-hero', '-hero', 'hero', 'illustration']
    for i, tag in enumerate(order):
        if tag in low:
            return i
    return len(order)


def pick_hero(files, slug, draft_stem):
    imgs = [f for f in files
            if Path(f['name']).suffix.lower() in IMG_EXT
            and (f['name'].lower().startswith(slug.lower())
                 or f['name'].lower().startswith(draft_stem.lower()))]
    if not imgs:
        return None
    imgs.sort(key=lambda f: (hero_rank(f['name'], slug), -len(f['name'])))
    return imgs[0]


def to_jpg(path):
    if path.suffix.lower() != '.gif':
        return path
    from PIL import Image
    im = Image.open(path).convert('RGB')
    out = path.with_suffix('.jpg')
    im.save(out, 'JPEG', quality=92)
    path.unlink(missing_ok=True)
    return out


def is_published(slug):
    return (POSTS / f'{slug}.json').exists()


def meta_from_draft(text, draft):
    def grab(key):
        m = re.search(rf'(?im)^\**{key}:\**\s*(.+?)\s*$', text)
        return m.group(1).strip() if m else ''
    ticker = (draft.get('ticker') or '').upper()
    sector = (draft.get('sector') or '').lower()
    title = draft.get('title') or ''
    return {
        'subtitle': grab('Subtitle'),
        'tags': grab('Tags') or ','.join(x for x in [ticker, sector] if x),
        'alt': grab('Alt') or f'Editorial illustration for {title}'.strip(),
        'sentiment': grab('Sentiment') or 'neutral',
    }


def publish_one(md_path, hero_path, meta):
    cmd = [sys.executable, str(ROOT / 'scripts' / 'drive_publish.py'),
           '--md', str(md_path), '--write', '--upload',
           '--sentiment', meta['sentiment'],
           '--tags', meta['tags'],
           '--alt', meta['alt']]
    if meta['subtitle']:
        cmd += ['--subtitle', meta['subtitle']]
    if hero_path:
        cmd += ['--hero', str(hero_path)]
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    if r.returncode == 2:
        return 'already', ''
    if r.returncode != 0:
        return 'failed', (r.stdout + r.stderr)[-1200:]
    return 'published', (r.stdout + r.stderr).strip().splitlines()[-1]


def verify(slug):
    url = f'https://readthesignal.net/article/{slug}/'
    try:
        req = urllib.request.Request(url, headers=DL_UA)
        with urllib.request.urlopen(req, timeout=30) as r:
            body = r.read().decode('utf-8', 'ignore')
        return r.status == 200 and slug in body
    except Exception:
        return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--deploy', action='store_true', help='build + deploy once after publishing')
    ap.add_argument('--slug', action='append', help='only this slug (repeatable)')
    a = ap.parse_args()

    files = listing()
    drafts = [f for f in files if f['name'].lower().endswith('.md')]
    print(f'drafts: {len(drafts)}')

    pending = []
    for f in drafts:
        md_path = INBOX / f['name']
        if a.dry_run and not md_path.exists():
            # fetch just enough to read the slug
            try:
                download(f['id'], f['name'], md_path)
            except Exception as e:
                print(f'  ! {f["name"]}: {e}')
                continue
        if not md_path.exists():
            continue
        d = parse(str(md_path))
        slug = d.get('slug')
        if not slug:
            print(f'  ! {f["name"]}: no Slug line, skipped')
            continue
        if a.slug and slug not in a.slug:
            continue
        if is_published(slug):
            continue
        pending.append((f, md_path, d, slug, pick_hero(files, slug, Path(f['name']).stem)))

    if not pending:
        print('nothing new to publish')
        return

    print(f'pending: {len(pending)}')
    for f, md_path, d, slug, hero in pending:
        print(f'  - {slug}  ({f["name"]})  hero={hero["name"] if hero else "NONE"}')

    if a.dry_run:
        return

    results = []
    for f, md_path, d, slug, hero in pending:
        md_path = INBOX / f['name']
        if not md_path.exists():
            download(f['id'], f['name'], md_path)
        hero_path = None
        if hero:
            hero_path = INBOX / hero['name']
            if not hero_path.exists():
                download(hero['id'], hero['name'], hero_path)
            hero_path = to_jpg(hero_path)
        text = md_path.read_text(errors='ignore')
        meta = meta_from_draft(text, d)
        status, note = publish_one(md_path, hero_path, meta)
        print(f'  {status:9} {slug}' + (f'  [{note}]' if note else ''))
        results.append((slug, status))

    made = [s for s, st in results if st == 'published']
    if not made:
        print('no new articles written; deploy skipped')
        return

    if a.deploy:
        print(f'building + deploying once for {len(made)} article(s) ...')
        r = subprocess.run(['bash', 'deploy.sh'], cwd=ROOT, capture_output=True, text=True)
        ok = r.returncode == 0
        print('deploy:', 'OK' if ok else 'FAILED')
        if not ok:
            print((r.stdout + r.stderr)[-1500:])
            sys.exit(1)
        for slug in made:
            print(f'  live {slug}:', verify(slug))


if __name__ == '__main__':
    main()
