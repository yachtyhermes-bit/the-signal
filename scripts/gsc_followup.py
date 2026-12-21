#!/usr/bin/env python3
"""GSC follow-up: domain property access, sitemaps, URL inspection, perf. Prints JSON to stdout."""
import json, sys, datetime
from google.oauth2 import service_account
from googleapiclient.discovery import build

KEY = "/home/chino/thesignal/.credentials/the-signal-analytics.json"
creds = service_account.Credentials.from_service_account_file(
    KEY, scopes=["https://www.googleapis.com/auth/webmasters.readonly"])
web = build("searchconsole", "v1", credentials=creds, cache_discovery=False)

PROP = "sc-domain:readthesignal.net"
URLS = [
    "https://readthesignal.net/zscaler-zero-trust-cloud-security-2026/",
    "https://readthesignal.net/rocket-lab-record-revenue-surge-2026/",
    "https://readthesignal.net/broadcom-custom-ai-asic-dominance-2026/",
    "https://readthesignal.net/tsm-ai-chip-monopoly-2026/",
]

out = {}

# 1. properties visible to the service account
try:
    out["sites"] = web.sites().list().execute()
except Exception as e:
    out["sites_error"] = repr(e)

# 2. sitemaps on domain property
try:
    out["sitemaps_domain"] = web.sitemaps().list(siteUrl=PROP).execute()
except Exception as e:
    out["sitemaps_domain_error"] = repr(e)

# also url-prefix for comparison
try:
    out["sitemaps_prefix"] = web.sitemaps().list(siteUrl="https://readthesignal.net/").execute()
except Exception as e:
    out["sitemaps_prefix_error"] = repr(e)

# 3. URL inspection (inspections are on url-prefix property; try domain too)
out["inspect"] = {}
for u in URLS:
    rec = {}
    for prop in [PROP, "https://readthesignal.net/"]:
        try:
            r = web.urlInspection().index().inspect(body={
                "inspectionUrl": u, "siteUrl": prop, "languageCode": "en-US"}).execute()
            rec[prop] = r.get("inspectionResult", {})
        except Exception as e:
            rec[prop] = {"error": repr(e)}
    out["inspect"][u] = rec

# 4. search analytics on domain property
def sa(prop, days, dims=None):
    end = datetime.date.today() - datetime.timedelta(days=2)
    start = end - datetime.timedelta(days=days)
    body = {"startDate": str(start), "endDate": str(end), "rowLimit": 25000}
    if dims:
        body["dimensions"] = dims
    return web.searchanalytics().query(siteUrl=prop, body=body).execute()

out["perf"] = {}
for label, prop in [("domain", PROP), ("prefix", "https://readthesignal.net/")]:
    for d in (30, 180):
        try:
            r = sa(prop, d)
            out["perf"][f"{label}_{d}d"] = r.get("rows", [])
        except Exception as e:
            out["perf"][f"{label}_{d}d_error"] = repr(e)
    try:
        out["perf"][f"{label}_30d_pages"] = sa(prop, 30, ["page"]).get("rows", [])
        out["perf"][f"{label}_30d_country"] = sa(prop, 30, ["country"]).get("rows", [])
        out["perf"][f"{label}_30d_device"] = sa(prop, 30, ["device"]).get("rows", [])
    except Exception as e:
        out["perf"][f"{label}_30d_dims_error"] = repr(e)

# 5. index coverage approximation via SA? (no API) -- sample sitemap URLs from live sitemap
out["generated"] = datetime.datetime.utcnow().isoformat() + "Z"
print(json.dumps(out, indent=1))
