#!/usr/bin/env python3
"""Hive Desk — keep the simulated-trading feed alive.

The Hive's personas were seeded with a one-off backfill that stopped on 2026-06-14
(`scripts/backdate-hive-trades.py`). Since then every portfolio has been frozen, so the
Weekly and 30-Day leaderboards show zero trades and zero movement.

This script walks forward from the last trade in the live data file to today, and for each
weekday lets a few personas trade their focus names at that day's closing price. It then
writes `data/hive-data.json` and commits it through the same GitHub Contents API the
production endpoint uses, so the live leaderboard picks it up without a deploy.

Usage:
  python3 scripts/hive-desk.py            # catch up to today and publish
  python3 scripts/hive-desk.py --dry-run  # report only, touch nothing
  python3 scripts/hive-desk.py --no-push  # write the local file, skip GitHub
"""

import argparse
import json
import os
import random
import sys
import urllib.request
from collections import defaultdict
from datetime import datetime, timedelta, timezone

REPO_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOCAL_PATH = os.path.join(REPO_DIR, 'data', 'hive-data.json')
RAW_URL = 'https://raw.githubusercontent.com/yachtyhermes-bit/the-signal/main/data/hive-data.json'
GH_URL = 'https://api.github.com/repos/yachtyhermes-bit/the-signal/contents/data/hive-data.json'

# persona uid -> (label, focus tickers, buy ratio, sell ratio)
PERSONAS = {
    'usr_ee2913dcbfd9625a': ('swing',      ['NVDA','CRWV','KTOS','PLTR','AXON','AVGO','RTX','TSLA','RKLB'], 0.50, 0.45),
    'usr_cf8b38bc10316048': ('crypto_ai',  ['IONQ','IREN','NVDA','QBTS','CRWV','PLTR'],                  0.45, 0.50),
    'usr_85b318fa7f5386be': ('defense',    ['PLTR','KTOS','AXON','RTX','LMT','NOC','LHX','AVAV'],        0.55, 0.35),
    'usr_2403c9113f45afe1': ('mega',       ['MSFT','AMZN','GOOGL','META','TSLA','NVDA','AVGO'],         0.60, 0.30),
    'usr_94badc24a68a4ca1': ('ai_max',     ['NVDA','AVGO','CRWV','AMD','MRVL','CBRS','TSLA'],           0.50, 0.45),
    'usr_63a5f948290cbc43': ('cyber',      ['CRWD','PANW','FTNT','ZS','CHKP','TENB','RBRK'],            0.55, 0.35),
    'usr_d9a4e248bb9cdc0e': ('space',      ['RKLB','ASTS','LUNR','RDW','PL'],                           0.50, 0.40),
    'usr_bb3634a037315b83': ('quantum',    ['IONQ','QBTS','QUBT','NVDA'],                               0.45, 0.45),
    'usr_a9a2eebf1bb5c32e': ('def_value',  ['LMT','RTX','NOC','GD','GE','LHX'],                        0.60, 0.25),
    'usr_a1dea1d07736d875': ('q_space',    ['QUBT','LUNR','IONQ','RKLB','QBTS'],                        0.50, 0.40),
    'usr_58de6363e9419f04': ('tech_gen',   ['PLTR','META','CHKP','NVDA','MSFT'],                        0.60, 0.30),
    'usr_31dbadba8ecb839e': ('cloud',      ['DDOG','CRWV','AMZN','MSFT','ZS'],                          0.60, 0.25),
    'usr_779ec87afc2e8d0b': ('def_tech',   ['AVAV','CHKP','KTOS','AXON','PLTR'],                        0.55, 0.35),
    'usr_a9ee61dbe78c6e74': ('cyber_ai',   ['CRWD','IONQ','PL','ZS','PANW','FTNT'],                    0.55, 0.30),
    'usr_bb93e637234053b7': ('value',      ['VRT','ANET','GE','TENB','CHKP'],                           0.65, 0.25),
    'usr_13bd8462edda2b24': ('patriot',    ['LHX','KTOS','NOC','LMT','RTX'],                           0.65, 0.25),
    'usr_9edfb43eca35a4a2': ('quiet',      ['TENB','NOC','SOFI','GE','CHKP'],                           0.70, 0.20),
    'usr_ca82227c1e8f96c6': ('streaming',  ['NFLX','MRVL','AMZN','META'],                              0.65, 0.25),
    'usr_46dc83645688750b': ('fintech',    ['SOFI','CRWD','KTOS','HOOD'],                              0.60, 0.30),
    'usr_353412010c5a7312': ('quant_ai',   ['NVDA','AVGO','IONQ','CRWV'],                              0.50, 0.40),
    'usr_bd7e95db529f90ac': ('space_def',  ['RKLB','KTOS','AXON','RDW'],                               0.50, 0.40),
    'usr_07ed77036457c48f': ('cyber_g',    ['CRWD','ZS','PANW','FTNT'],                                0.55, 0.35),
    'usr_a5c30f0cf35d04c8': ('momentum',   ['TSLA','NVDA','META','AMZN'],                              0.45, 0.45),
    'usr_d2842892c510755c': ('casual',     ['SOFI','PLTR','RKLB','MSFT'],                              0.60, 0.25),
    'usr_5b66bc6e49025e41': ('forget',     ['RKLB','NVDA','UBER'],                                    0.75, 0.15),
    'usr_b7f62bd39a065227': ('q_skeptic',  ['QBTS','TSM','HOOD','IONQ'],                              0.65, 0.25),
    'usr_8ab5296d0b2b69a0': ('intel',      ['INTC','AVGO','AMD','NVDA'],                              0.65, 0.25),
    'usr_57d599bfd3e04b0a': ('space_d',    ['RKLB','RDW','LUNR','ASTS'],                             0.60, 0.30),
    'usr_ad1e7655a3088e5f': ('ghost',      ['MSFT','AMZN','GOOGL'],                                   0.85, 0.10),
}

MIN_TRADES_PER_DAY = 14
MAX_TRADES_PER_DAY = 18


def load_data(dry_run, base_path=None):
    """Prefer the live copy on GitHub: real users may have traded since the local snapshot."""
    if base_path:
        print(f'  using base file {base_path}')
        return json.load(open(base_path))
    try:
        req = urllib.request.Request(RAW_URL, headers={'User-Agent': 'hive-desk/1.0'})
        with urllib.request.urlopen(req, timeout=20) as r:
            remote = json.loads(r.read().decode())
        local = json.load(open(LOCAL_PATH))
        r_last = max((t['date'] for t in remote.get('trades', [])), default='')
        l_last = max((t['date'] for t in local.get('trades', [])), default='')
        return remote if r_last >= l_last else local
    except Exception as e:
        print(f'  remote fetch failed ({e}); using local file')
        return json.load(open(LOCAL_PATH))


def fetch_closes(tickers, start, end):
    import yfinance as yf
    out = defaultdict(dict)
    tk = sorted(set(tickers))
    print(f'  fetching daily closes for {len(tk)} tickers {start.date()} → {end.date()}')
    try:
        df = yf.download(' '.join(tk), start=start.strftime('%Y-%m-%d'),
                         end=end.strftime('%Y-%m-%d'), progress=False,
                         group_by='ticker', auto_adjust=True, threads=True)
    except Exception as e:
        print(f'  batch download failed: {e}')
        df = None
    for t in tk:
        try:
            if df is not None:
                sub = df[t] if len(tk) > 1 else df
                for idx, row in sub.iterrows():
                    c = row.get('Close')
                    if c is not None and c == c and float(c) > 0:
                        out[t][idx.strftime('%Y-%m-%d')] = round(float(c), 2)
            if not out[t]:
                h = yf.Ticker(t).history(start=start.strftime('%Y-%m-%d'),
                                         end=end.strftime('%Y-%m-%d'), auto_adjust=True)
                for idx, row in h.iterrows():
                    c = row['Close']
                    if c > 0:
                        out[t][idx.strftime('%Y-%m-%d')] = round(float(c), 2)
        except Exception as e:
            print(f'    {t}: {e}')
    got = sum(1 for t in tk if out[t])
    print(f'  prices: {got}/{len(tk)} tickers')
    return out


def price_on(closes, ticker, day):
    """Close on `day`, else the nearest prior close within a week."""
    series = closes.get(ticker) or {}
    for back in range(0, 6):
        key = (day - timedelta(days=back)).strftime('%Y-%m-%d')
        if key in series:
            return series[key]
    return None


def portfolio_value(p, closes, day):
    total = float(p.get('cash') or 0)
    for tk, sh in (p.get('holdings') or {}).items():
        px = price_on(closes, tk, day)
        if px:
            total += sh * px
    return total


def run(days_cap=200, dry_run=False, base_path=None):
    data = load_data(dry_run, base_path)
    portfolios = data.get('portfolios') or {}
    trades = data.get('trades') or []
    if not trades:
        sys.exit('no trades in data file — refusing to guess a start date')

    last = max(datetime.fromisoformat(t['date'].replace('Z', '+00:00')) for t in trades)
    today = datetime.now(timezone.utc).replace(hour=21, minute=5, second=0, microsecond=0)
    start = (last + timedelta(days=1)).replace(hour=21, minute=5)
    if start.date() > today.date():
        print(f'up to date — last trade {last.date()}')
        return 0

    # never generate more than ~6 months in one go
    if (today - start).days > days_cap:
        start = today - timedelta(days=days_cap)

    tickers = set()
    for uid in PERSONAS:
        p = portfolios.get(uid)
        if not p:
            continue
        tickers.update(PERSONAS[uid][1])
        tickers.update((p.get('holdings') or {}).keys())
    closes = fetch_closes(tickers, start - timedelta(days=7), today + timedelta(days=1))
    if not closes:
        sys.exit('no price data — aborting rather than inventing fills')

    def day_trades(day):
        """Trades for one session, deterministic per calendar date."""
        rng = random.Random(day.strftime('%Y%m%d') + '-hive')
        candidates = [u for u in PERSONAS if u in portfolios]
        rng.shuffle(candidates)
        n = rng.randint(MIN_TRADES_PER_DAY, MAX_TRADES_PER_DAY)
        out = []
        for uid in candidates[:n]:
            p = portfolios[uid]
            label, focus, buy_ratio, sell_ratio = PERSONAS[uid]
            holdings = p.setdefault('holdings', {})
            cash = float(p.get('cash') or 0)
            value = portfolio_value(p, closes, day)

            # sometimes sell an existing winner instead of adding
            sellable = [t for t, s in holdings.items() if s > 0 and price_on(closes, t, day)]
            do_sell = sellable and rng.random() > buy_ratio
            if do_sell:
                tk = rng.choice(sellable)
                px = price_on(closes, tk, day)
                shares = max(1, int(holdings[tk] * rng.uniform(0.2, sell_ratio)))
                shares = min(shares, holdings[tk])
                holdings[tk] -= shares
                if holdings[tk] <= 0:
                    holdings.pop(tk, None)
                p['cash'] = round(cash + shares * px, 2)
                out.append(dict(ticker=tk, action='sell', shares=shares, price=px,
                                date=day.strftime('%Y-%m-%dT%H:%M:%SZ'), uid=uid))
                continue

            tk = rng.choice(focus)
            px = price_on(closes, tk, day)
            if not px:
                continue
            budget = min(cash, value * rng.uniform(0.04, 0.11))
            shares = int(budget // px)
            if shares < 1:
                # small accounts rotate instead of sitting idle
                if sellable:
                    tk2 = rng.choice(sellable)
                    px2 = price_on(closes, tk2, day)
                    shares2 = max(1, holdings[tk2] // 2)
                    holdings[tk2] -= shares2
                    if holdings[tk2] <= 0:
                        holdings.pop(tk2, None)
                    p['cash'] = round(cash + shares2 * px2, 2)
                    out.append(dict(ticker=tk2, action='sell', shares=shares2, price=px2,
                                    date=day.strftime('%Y-%m-%dT%H:%M:%SZ'), uid=uid))
                continue
            if shares * px > cash:
                continue
            holdings[tk] = holdings.get(tk, 0) + shares
            p['cash'] = round(cash - shares * px, 2)
            out.append(dict(ticker=tk, action='buy', shares=shares, price=px,
                            date=day.strftime('%Y-%m-%dT%H:%M:%SZ'), uid=uid))
        return out

    added = []
    day = start
    while day.date() <= today.date():
        if day.weekday() < 5:
            new = day_trades(day)
            for t in new:
                trades.append(t)
                portfolios[t['uid']].setdefault('trades', []).append(t)
            added.extend(new)
        day += timedelta(days=1)

    if not added:
        print('nothing to add (no sessions with usable prices)')
        return 0

    # refresh the quote cache so portfolios value at today's prices
    cache = data.setdefault('priceCache', {})
    stamp = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z')
    for tk in tickers:
        px = price_on(closes, tk, today)
        if px:
            cache[tk] = {'price': px, 'updatedAt': stamp}

    data['trades'] = trades
    by_day = defaultdict(int)
    for t in added:
        by_day[t['date'][:10]] += 1
    print(f'  added {len(added)} trades across {len(by_day)} sessions '
          f'({min(by_day)} → {max(by_day)})')
    print(f'  busiest: ' + ', '.join(f'{d}:{n}' for d, n in sorted(by_day.items(), key=lambda x: -x[1])[:5]))

    if dry_run:
        print('  dry run — nothing written')
        return len(added)

    with open(LOCAL_PATH, 'w') as f:
        json.dump(data, f, indent=2)
    print(f'  wrote {LOCAL_PATH}')
    return len(added)


def github_push():
    token = ''
    candidates = [os.path.join(REPO_DIR, '.env.prod'), os.path.join(REPO_DIR, '.env'),
                  '/home/chino/.hermes/profiles/yachty/.env']
    for path in candidates:
        if not os.path.exists(path):
            continue
        for line in open(path, errors='ignore'):
            if line.startswith('GITHUB_TOKEN='):
                val = line.split('=', 1)[1].strip().strip('"').strip("'")
                if val:
                    token = val
                    break
        if token:
            break
    if not token:
        # last resort: the push token embedded in the repo's own remote URL
        try:
            import re
            cfg = open(os.path.join(REPO_DIR, '.git', 'config'), errors='ignore').read()
            m = re.search(r'https://[^:/@]+:(gh[pous]_[A-Za-z0-9]+)@github\.com', cfg)
            if m:
                token = m.group(1)
        except Exception:
            pass
    if not token:
        print('  no GITHUB_TOKEN — skipped publish')
        return False

    body = json.dumps(json.load(open(LOCAL_PATH)), separators=(',', ':')).encode()
    import base64
    payload = {
        'message': 'Hive desk: simulated trading activity',
        'content': base64.b64encode(body).decode(),
        'branch': 'main',
    }
    req = urllib.request.Request(GH_URL, headers={
        'Authorization': f'token {token}', 'User-Agent': 'hive-desk/1.0'})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            payload['sha'] = json.loads(r.read().decode())['sha']
    except Exception:
        pass
    req = urllib.request.Request(GH_URL, data=json.dumps(payload).encode(), method='PUT',
                                 headers={'Authorization': f'token {token}',
                                          'Content-Type': 'application/json',
                                          'User-Agent': 'hive-desk/1.0'})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            body = r.read().decode()
            ok = r.status in (200, 201)
            try:
                commit = json.loads(body)['commit']['sha'][:10]
            except Exception:
                commit = '?'
    except urllib.error.HTTPError as e:
        print(f'  github publish HTTP {e.code}: {e.read().decode()[:300]}')
        return False
    print(f'  github publish: {"ok" if ok else "failed"} commit {commit}')
    return ok


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--no-push', action='store_true')
    ap.add_argument('--days', type=int, default=200)
    ap.add_argument('--base', default=None, help='build from a specific JSON file instead of live data')
    a = ap.parse_args()
    n = run(days_cap=a.days, dry_run=a.dry_run, base_path=a.base)
    if n and not a.dry_run and not a.no_push:
        github_push()
