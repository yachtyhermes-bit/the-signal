#!/usr/bin/env python3
"""Coverage sample: inspect N sitemap URLs, append each result to /tmp/coverage_rows.jsonl."""
import json, re, random, urllib.request, time, sys, os
from google.oauth2 import service_account
from googleapiclient.discovery import build

N = int(sys.argv[1]) if len(sys.argv) > 1 else 80
OUT = "/tmp/coverage_rows.jsonl"
creds = service_account.Credentials.from_service_account_file(
    "/home/chino/thesignal/.credentials/the-signal-analytics.json",
    scopes=["https://www.googleapis.com/auth/webmasters.readonly"])
web = build("searchconsole", "v1", credentials=creds, cache_discovery=False)
PROP = "sc-domain:readthesignal.net"

sm = urllib.request.urlopen(urllib.request.Request("https://readthesignal.net/sitemap.xml",
        headers={"User-Agent": "Mozilla/5.0"}), timeout=25).read().decode()
urls = re.findall(r"<loc>(.*?)</loc>", sm)
rng = random.Random(20261221)
sample = rng.sample(urls, min(N, len(urls)))

done = set()
if os.path.exists(OUT):
    for line in open(OUT):
        try: done.add(json.loads(line)["url"])
        except Exception: pass

f = open(OUT, "a")
for i, u in enumerate(sample):
    if u in done: continue
    for attempt in range(3):
        try:
            r = web.urlInspection().index().inspect(body={
                "inspectionUrl": u, "siteUrl": PROP, "languageCode": "en-US"}).execute()
            idx = r.get("inspectionResult", {}).get("indexStatusResult", {})
            f.write(json.dumps({"url": u, "verdict": idx.get("verdict"), "coverageState": idx.get("coverageState"),
                                "lastCrawl": idx.get("lastCrawlTime"), "googleCanonical": idx.get("googleCanonical"),
                                "userCanonical": idx.get("userCanonical")}) + "\n")
            f.flush()
            break
        except Exception as e:
            if attempt == 2:
                f.write(json.dumps({"url": u, "error": repr(e)[:200]}) + "\n"); f.flush()
            time.sleep(3 * (attempt + 1))
    time.sleep(0.4)
    if i % 10 == 0:
        print(f"{i}/{len(sample)}", flush=True)
print("DONE", len(sample), flush=True)
