import json, urllib.request

def get(u):
    r = urllib.request.Request(u, headers={'User-Agent': 'check'})
    return json.load(urllib.request.urlopen(r, timeout=25))

raw = get('https://raw.githubusercontent.com/yachtyhermes-bit/the-signal/main/data/hive-data.json?x=1')
print('github trades:', len(raw['trades']), 'last:', max(t['date'] for t in raw['trades']))

for name in ('weekly', 'monthly'):
    d = get(f'https://readthesignal.net/api/hive?leaderboard={name}&t=999')
    lb = d.get('leaderboard') or []
    with_trades = [r for r in lb if r.get('trades')]
    print(f"{name}: rows={len(lb)} with_trades={len(with_trades)} top="
          f"{lb[0].get('displayName')} {lb[0].get('return')}% trades={lb[0].get('trades')}")
