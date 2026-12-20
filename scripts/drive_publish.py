#!/usr/bin/env python3
"""Publish an article dropped in the Signal Articles Drive folder.

Reads the "PUBLISH:" markdown shape used by the daily drop:
  **Ticker:** / **Sector:** / **Slug:** / **Title:** / **Byline:**
  ## Article / ## Bottom line / ## Key terms / ## Sources
Builds articles/posts/<slug>.json, prepares a 1920x1080 hero, uploads it to R2.

Usage:
  python3 scripts/drive_publish.py --md drive_inbox/nvda.md --hero drive_inbox/nvda-hero.jpg
  python3 scripts/drive_publish.py --md ... --hero ... --write   # write files
"""
import argparse
import json
import os
import re
import subprocess
import sys

REPO = '/home/chino/thesignal'
POSTS = os.path.join(REPO, 'articles', 'posts')
IMGDIR = os.path.join(REPO, 'public', 'img', 'articles')


def strip_md(text):
    text = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', text)
    text = re.sub(r'(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)', r'<em>\1</em>', text)
    text = re.sub(r'`(.+?)`', r'\1', text)
    return text


def parse(md_path):
    raw = open(md_path, encoding='utf-8').read()
    lines = raw.splitlines()
    fields = {}
    for ln in lines:
        clean = ln.strip().replace('**', '')
        m = re.match(r'(Ticker|Sector|Slug|Title|Byline):\s*(.+?)\s*$', clean)
        if m:
            fields[m.group(1).lower()] = m.group(2)

    def section(name):
        out, on = [], False
        for ln in lines:
            head = None
            m = re.match(r'^##\s+(.+?)\s*$', ln)
            if m:
                head = m.group(1)
            else:
                m = re.match(r'^(Article|Bottom line|Key terms|Sources):\s*$', ln.strip(), re.I)
                if m:
                    head = m.group(1)
            if head is not None:
                on = head.strip().lower() == name.lower()
                continue
            if on:
                out.append(ln)
        return '\n'.join(out).strip()

    article = section('Article')
    paras = [p.strip().replace('\n', ' ') for p in re.split(r'\n\s*\n', article) if p.strip()]
    body = ''.join(f'<p>{strip_md(p)}</p>' for p in paras)

    bottom = ' '.join(section('Bottom line').split())
    if not bottom:
        # some drops end the Article with an inline "Bottom line: ..." paragraph
        m2 = re.search(r'(?is)<p>\s*Bottom line:\s*(.+?)</p>', body)
        if m2:
            bottom = re.sub(r'<[^>]+>', '', m2.group(1)).strip()
            body = body.replace(m2.group(0), '')

    key_terms = []
    for ln in section('Key terms').splitlines():
        ln = ln.strip()
        if not ln or ln.startswith('#'):
            continue
        ln = ln.lstrip('- ').strip()
        parts = re.split(r'\s+[\u2014\u2013]\s+|\s+-\s+', ln, maxsplit=1)
        if len(parts) == 2 and len(parts[0]) < 60:
            key_terms.append({'term': parts[0].strip(), 'definition': parts[1].strip()})

    links = []
    for ln in section('Sources').splitlines():
        ln = ln.strip()
        if not ln:
            continue
        ln = ln.lstrip('-*').strip()
        m = re.search(r'(https?://\S+)', ln)
        if not m:
            continue
        url = m.group(1).rstrip('.,)')
        label = ln[: m.start()].strip().rstrip(':').strip()
        links.append({'label': label, 'url': url})

    disclosure = ''
    for ln in lines:
        if 'not investment advice' in ln.lower() or 'not financial advice' in ln.lower():
            disclosure = ln.strip().lstrip('> ').strip()
            break
    if not disclosure:
        # house standard: every article carries the disclosure line
        disclosure = 'This article is for information only and is not investment advice.'
    body += f'<p class="disclosure">{disclosure}</p>'

    fields.update(
        bodyHtml=body,
        bottomLine=bottom,
        keyTerms=key_terms,
        links=links,
        disclosure=disclosure,
    )
    return fields


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--md', required=True)
    ap.add_argument('--hero', required=True)
    ap.add_argument('--date', default=None)
    ap.add_argument('--sentiment', default='neutral')
    ap.add_argument('--subtitle', default='')
    ap.add_argument('--tags', default='')
    ap.add_argument('--alt', default='')
    ap.add_argument('--caption', default='Photo: The Signal / AI-generated.')
    ap.add_argument('--write', action='store_true')
    ap.add_argument('--upload', action='store_true')
    a = ap.parse_args()

    f = parse(a.md)
    missing = [k for k in ('ticker', 'sector', 'slug', 'title') if not f.get(k)]
    if missing:
        sys.exit(f'DRAFT FORMAT ERROR: {a.md} is missing {", ".join(missing)}. '
                 f'Expected Ticker/Sector/Slug/Title lines, a body under "Article:", '
                 f'plus Bottom line / Key terms / Sources.')
    if not f.get('bodyHtml'):
        sys.exit(f'DRAFT FORMAT ERROR: no article body found in {a.md} (needs an "Article:" section).')
    slug = f['slug']
    ticker = f['ticker'].upper()
    out_json = os.path.join(POSTS, f'{slug}.json')
    if os.path.exists(out_json):
        print(f'ALREADY PUBLISHED: {slug}')
        sys.exit(2)

    from datetime import datetime, timezone
    date = a.date or datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')

    words = len(re.findall(r'\w+', re.sub(r'<[^>]+>', ' ', f['bodyHtml'])))
    read_min = max(3, round(words / 240))

    doc = {
        'slug': slug,
        'title': f['title'],
        'subtitle': a.subtitle,
        'summary': f['bottomLine'][:300],
        'format': 'explainer',
        'ticker': ticker,
        'tickers': [ticker],
        'sector': f['sector'],
        'sentiment': a.sentiment,
        'date': date,
        'featured': False,
        'premium': False,
        'bodyHtml': f['bodyHtml'],
        'bottomLine': f['bottomLine'],
        'keyTerms': f['keyTerms'],
        'links': f['links'],
        'tags': [t.strip() for t in a.tags.split(',') if t.strip()],
        'meta': {
            'author': 'Charles Osi' if ('editorial' in str(f.get('byline', '')).lower() or 'the signal' in str(f.get('byline', '')).lower()) else f.get('byline', 'Charles Osi'),
            'estimatedReadTime': f'{read_min} min',
        },
        'image': {
            'src': f'/img/articles/{slug}.jpg',
            'fit': 'cover',
            'caption': a.caption,
            'alt': a.alt or f['title'],
        },
    }

    print(json.dumps({k: v for k, v in doc.items() if k not in ('bodyHtml', 'keyTerms', 'links')}, indent=1)[:1200])
    print('paragraphs', doc['bodyHtml'].count('<p>'), 'words', words, 'read', read_min)
    print('keyTerms', len(doc['keyTerms']), 'links', len(doc['links']), 'disclosure', bool(f['disclosure']))

    if not a.write:
        print('dry run — pass --write to create files')
        return

    from PIL import Image
    im = Image.open(a.hero)
    w, h = im.size
    target = 16 / 9
    if w / h > target:
        nw = int(h * target)
        im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
    elif w / h < target:
        nh = int(w / target)
        im = im.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
    im = im.resize((1920, 1080), Image.LANCZOS).convert('RGB')
    os.makedirs(IMGDIR, exist_ok=True)
    dest = os.path.join(IMGDIR, f'{slug}.jpg')
    for q in (82, 78, 74, 70):
        im.save(dest, 'JPEG', quality=q, optimize=True, progressive=True)
        if os.path.getsize(dest) < 400000:
            break
    print('hero', dest, os.path.getsize(dest), 'bytes')
    # Refuse silent hero reuse: the Drive draft package sometimes ships an
    # older article's hero file, which makes several tickers share one picture.
    import hashlib
    h_new = hashlib.md5(open(dest, 'rb').read()).hexdigest()
    for d in (IMGDIR, os.path.join(REPO, '_backup_dist', 'img', 'articles')):
        for f in os.listdir(d):
            if f == f'{slug}.jpg' or not f.lower().endswith('.jpg'):
                continue
            p = os.path.join(d, f)
            if hashlib.md5(open(p, 'rb').read()).hexdigest() == h_new:
                print(f'  \u26a0\ufe0f HERO DUPLICATE: {slug}.jpg is byte-identical to {f} — generate a fresh hero')

    with open(out_json, 'w', encoding='utf-8') as fh:
        json.dump(doc, fh, ensure_ascii=False, indent=1)
    print('wrote', out_json)

    if a.upload:
        r = subprocess.run([sys.executable, 'scripts/r2_upload.py', 'hero', slug], cwd=REPO,
                           capture_output=True, text=True)
        print(r.stdout.strip()[:400] or r.stderr.strip()[:400])


if __name__ == '__main__':
    main()
