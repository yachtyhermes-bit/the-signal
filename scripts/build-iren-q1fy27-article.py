#!/usr/bin/env python3
"""Assemble the IREN Q1 FY27 article JSON from the Gemini draft."""
import json
import re

SLUG = "iren-ai-cloud-revenue-triples-construction-test-2026"
DRAFT = "/tmp/draft-iren-ai-cloud-revenue-triples-construction-test-2026.md"
OUT = f"/home/chino/thesignal/articles/posts/{SLUG}.json"

raw = open(DRAFT, encoding="utf-8").read()
# normalise typographic punctuation to straight ASCII
raw = raw.replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"')

title = re.search(r"^TITLE:\s*(.+)$", raw, re.M).group(1).strip()
subtitle = re.search(r"^SUBTITLE:\s*(.+)$", raw, re.M).group(1).strip()
summary = re.search(r"^SUMMARY:\s*(.+)$", raw, re.M).group(1).strip()
body = raw.split("---BODY---", 1)[1].strip()

# --- surgical factual-precision fixes (verified against the 8-K / 10-Q / call) ---
FIXES = [
    ("roughly five gigawatts of secured power across North America and Europe",
     "roughly five gigawatts of secured power across four countries"),
    ("with roughly two-thirds tied to investment-grade counterparties like Microsoft and NVIDIA",
     "with roughly two-thirds tied to investment-grade counterparties, Microsoft chief among them"),
    ("which requested network cabling upgrades across its Texas deployments",
     "which requested upgrades to the network infrastructure across its Texas deployments"),
    ("Bloomberg reported this week that",
     "Bloomberg reported on Nov. 5 that"),
    ("The operational gross margin is already exceptional at 86%",
     "AI Cloud gross margin is already exceptional at 86%"),
    ("levels still roughly 70% below last year's high",
     "levels still more than 70% below last year's high"),
    ("IREN still faces $15 billion in planned capital expenditures through fiscal 2027.",
     "IREN still faces $15 billion of remaining planned capital expenditures for fiscal 2027."),
    ("While cash and committed deals cover $9 billion",
     "While cash and committed GPU financing cover $9 billion"),
    ("lock down that $6 billion funding round without diluting shareholders",
     "lock down that $6 billion of financing without diluting shareholders"),
    ("the final commissioning notice for the Childress site in January",
     "the commissioning of its next Childress capacity in January"),
]
for old, new in FIXES:
    assert old in body, f"FIX MISS: {old[:60]}"
    body = body.replace(old, new)

# markdown paragraphs -> <p>
paras = [p.strip() for p in body.split("\n\n") if p.strip()]
html_paras = []
for p in paras:
    p = " ".join(p.split())
    if p.startswith("<p"):
        html_paras.append(p)
    else:
        html_paras.append(f"<p>{p}</p>")

stats_card = (
    '<div class="stats-card"><div class="stats-card-title">The Numbers That Matter</div>'
    '<table class="stats-table">'
    '<tr><td class="stat-label">Price <span class="stats-live-badge">LIVE</span></td>'
    '<td class="stats-value" data-live-ticker="IREN" data-live-field="price">$18.03</td></tr>'
    '<tr><td class="stat-label">Market Cap</td><td class="stats-value">$7.7B</td></tr>'
    '<tr><td class="stat-label">Forward P/E</td><td class="stats-value">N/A</td></tr>'
    '<tr><td class="stat-label">Total Revenue (TTM)</td><td class="stats-value">$695.0M</td></tr>'
    '<tr><td class="stat-label">52-Week Low</td><td class="stats-value">$17.16</td></tr>'
    '<tr><td class="stat-label">52-Week High</td><td class="stats-value">$75.79</td></tr>'
    '<tr><td class="stat-label">Analyst Consensus</td><td class="stats-value">Buy (20 analysts)</td></tr>'
    '<tr><td class="stat-label">Analyst Target Mean</td><td class="stats-value">$75.42</td></tr>'
    '</table><div class="stats-card-note">Price refreshes live &middot; All other figures as of '
    'November 5, 2026</div></div>'
)
html_paras.insert(2, stats_card)

body_html = "".join(html_paras)

key_metrics = {
    "Price": 18.03,
    "Market Cap": "~$7.7B",
    "Forward P/E": "N/A",
    "Total Revenue (TTM)": "$695.0M",
    "52-Week Low": 17.16,
    "52-Week High": 75.79,
    "Analyst Consensus": "Buy (20 analysts)",
    "Analyst Target Mean": 75.42,
}

article = {
    "slug": SLUG,
    "title": title,
    "subtitle": subtitle,
    "summary": summary,
    "ticker": "IREN",
    "tickerName": "IREN Limited",
    "company": "IREN Limited",
    "sector": "ai",
    "sentiment": "neutral",
    "date": "2026-11-06T15:00:00Z",
    "price": 18.03,
    "featured": False,
    "premium": False,
    "image": {
        "src": f"/img/articles/{SLUG}.jpg",
        "fit": "cover",
        "caption": "Rows of solar panels on the Texas plains run toward a long low industrial campus on the horizon. IREN owns the land, the grid connection and the buildings behind its AI cloud contracts. Photo: The Signal / AI-generated.",
        "alt": "Aerial view of a large solar array on dry grassland sloping toward distant low white industrial buildings under a wide sky at golden hour.",
    },
    "tags": [
        "iren", "ai-cloud", "neocloud", "microsoft", "gpu-compute",
        "data-center-construction", "convertible-debt", "ai-capex",
        "contract-backlog", "bitcoin-mining",
    ],
    "links": [
        {"label": "IREN: fiscal Q1 2027 results (SEC 8-K exhibit) \u2192",
         "url": "https://www.sec.gov/Archives/edgar/data/1878848/000187884826000065/irenreportsq1-fy27result.htm"},
        {"label": "IREN: fiscal Q1 2027 Form 10-Q (capital commitments, debt, Microsoft design change) \u2192",
         "url": "https://www.sec.gov/Archives/edgar/data/1878848/000187884826000066/iren-20260930.htm"},
        {"label": "IREN: fiscal Q1 2027 earnings call transcript \u2192",
         "url": "https://stockanalysis.com/stocks/iren/transcripts/740046-q1-2027"},
        {"label": "CNBC: IREN beats on revenue as Microsoft deliveries slip \u2192",
         "url": "https://www.cnbc.com/2026/11/05/iren-earnings-report-q1-2027-.html"},
        {"label": "Bloomberg: Microsoft sours on neoclouds IREN, Nebius, Nscale on delays and costs \u2192",
         "url": "https://www.bloomberg.com/news/articles/2026-11-05/microsoft-sours-on-neoclouds-iren-nebius-nscale-on-delays-costs"},
        {"label": "IREN: the $9.7 billion Microsoft AI cloud contract (November 2025) \u2192",
         "url": "https://iren.com/resources/blog/iren-signs97-billion-agreement-with-microsoft-to-deploy-ai-cloud-infrastructure"},
        {"label": "IREN: SEC exhibit for the Microsoft agreement terms \u2192",
         "url": "https://www.sec.gov/Archives/edgar/data/1878848/000114036125040072/ef20058139_ex99-1.htm"},
        {"label": "Yahoo Finance: Nasdaq 100's worst session since March 2020 \u2192",
         "url": "https://finance.yahoo.com/markets/live/stock-market-today-thursday-november-5-dow-sp-500-nasdaq-plunge-chip-stocks-melt-down-193726491.html"},
        {"label": "StockAnalysis: IREN analyst consensus and price targets \u2192",
         "url": "https://stockanalysis.com/stocks/iren/forecast/"},
    ],
    "meta": {
        "author": "Charles Osi",
        "estimatedReadTime": "4 min",
        "keyMetrics": key_metrics,
        "relatedTickers": ["CRWV", "MSFT", "NVDA"],
        "seoKeywords": [
            "IREN stock",
            "IREN Q1 fiscal 2027 results",
            "IREN AI cloud revenue",
            "IREN Microsoft contract",
            "neocloud data center delays",
            "IREN net debt",
            "IREN backlog",
            "$4 billion ARR target",
            "IREN convertible notes",
            "AI infrastructure selloff",
        ],
        "youtubeIds": [],
    },
    "bodyHtml": body_html,
}

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(article, f, ensure_ascii=False, indent=2)
    f.write("\n")

words = len(re.sub(r"<[^>]+>", " ", body_html).split())
print(f"WROTE {OUT}")
print(f"body words: {words}")
print(f"title ({len(title.split())} words): {title}")
print("backslash-quote leak:", (chr(92) + chr(34)) in body_html)
print("old phrases remaining:", sum(body_html.count(o) for o, _ in FIXES))
print("stats cards:", body_html.count('class="stats-card"'), "| disclosure:", body_html.count('class="disclosure"'))
print("exact-price scan:", re.findall(r"\$\d{1,4}\.\d{2}", body_html))
