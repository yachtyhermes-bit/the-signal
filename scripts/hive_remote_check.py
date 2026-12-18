import base64, json, os, urllib.request

def token():
    for p in ('/home/chino/.hermes/profiles/yachty/.env',
              '/home/chino/thesignal/.env.prod'):
        for line in open(p, errors='ignore'):
            if line.startswith('GITHUB_TOKEN='):
                v = line.split('=', 1)[1].strip().strip('"').strip("'")
                if v:
                    return v
    return ''

t = token()
req = urllib.request.Request(
    'https://api.github.com/repos/yachtyhermes-bit/the-signal/contents/data/hive-data.json?ref=main',
    headers={'Authorization': f'token {t}', 'User-Agent': 'check'})
d = json.load(urllib.request.urlopen(req, timeout=25))
content = base64.b64decode(d['content'])
remote = json.loads(content)
print('api trades:', len(remote['trades']), 'last:', max(x['date'] for x in remote['trades']))
print('sha:', d['sha'][:10], 'size:', d['size'])
local = json.load(open('/home/chino/thesignal/data/hive-data.json'))
print('local trades:', len(local['trades']), 'last:', max(x['date'] for x in local['trades']))
