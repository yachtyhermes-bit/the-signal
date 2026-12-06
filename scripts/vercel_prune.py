#!/usr/bin/env python3
"""Keep only the newest N Vercel deployments so free-tier storage stays bounded.

Free teams get 10 GB of deployment storage; every deploy of this site is ~80 MB,
so without pruning the quota fills up after ~120 deploys. Run after each deploy
(deploy.sh does) or by hand:

    python3 scripts/vercel_prune.py --keep 3
"""
import argparse
import json
import os
import sys

import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
API = 'https://api.vercel.com'


def token():
    path = os.path.expanduser('~/.vercel/token')
    if not os.path.exists(path):
        return None
    return open(path).read().strip() or None


def project_meta():
    path = os.path.join(ROOT, '.vercel', 'project.json')
    if not os.path.exists(path):
        return None
    with open(path) as f:
        return json.load(f)


def deployments(headers, project_id, team_id):
    out, until = [], None
    while True:
        params = {'limit': 100, 'projectId': project_id, 'teamId': team_id}
        if until:
            params['until'] = until
        r = requests.get(f'{API}/v6/deployments', params=params, headers=headers, timeout=30)
        r.raise_for_status()
        data = r.json()
        batch = data.get('deployments', [])
        out += batch
        if len(batch) < 100:
            return out
        until = batch[-1]['created']


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--keep', type=int, default=3)
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()

    tok, meta = token(), project_meta()
    if not tok or not meta:
        print('prune: no Vercel token or project link, skipped')
        return 0
    headers = {'Authorization': f'Bearer {tok}'}
    deps = deployments(headers, meta['projectId'], meta['orgId'])
    deps.sort(key=lambda d: d['created'], reverse=True)
    victims = deps[a.keep:]
    print(f'prune: {len(deps)} deployments, keeping {min(a.keep, len(deps))}, removing {len(victims)}')
    removed = 0
    for d in victims:
        if a.dry_run:
            print(f'  would remove {d["url"]}')
            continue
        r = requests.delete(f'{API}/v13/deployments/{d["uid"]}',
                            params={'teamId': meta['orgId']}, headers=headers, timeout=30)
        if r.status_code in (200, 204):
            removed += 1
            print(f'  removed {d["url"]}')
        else:
            print(f'  failed {d["url"]}: {r.status_code} {r.text[:120]}')
    print(f'prune: removed {removed}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
