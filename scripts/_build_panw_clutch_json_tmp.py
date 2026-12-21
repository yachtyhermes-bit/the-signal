#!/usr/bin/env python3
"""Build the PANW/Clutch Security article JSON from the one-shot writer draft."""
import json, re, pathlib, datetime

SLUG = "panw-clutch-security-ai-agent-identity-2026"
import sys
DRAFT = pathlib.Path(sys.argv[1] if len(sys.argv)>1 else "/tmp/draft-panw-clutch-security-ai-agent-identity-2026.md")
OUT = pathlib.Path(sys.argv[2] if len(sys.argv)>2 else f"articles/posts/{SLUG}.json")

raw = DRAFT.read_text().strip()
head, body = raw.split("---BODY---", 1)

def field(name):
    m = re.search(rf"^{name}:\s*(.+)$", head, re.M)
    if not m:
        raise SystemExit(f"missing {name}")
    return m.group(1).strip()

title, subtitle, summary = field("TITLE"), field("SUBTITLE"), field("SUMMARY")

paras = [p.strip() for p in re.split(r"\n\s*\n", body.strip()) if p.strip()]

def to_html(p):
    if p.startswith("<p"):
        return p
    p = p.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return f"<p>{p}</p>"

html_paras = [to_html(p) for p in paras]

stats = (
    '<div class="stats-card"><div class="stats-card-title">The Numbers That Matter</div>'
    '<table class="stats-table">'
    '<tr><td class="stat-label">Price <span class="stats-live-badge">LIVE</span></td>'
    '<td class="stat-value" data-live-ticker="PANW" data-live-field="price">$487.45</td></tr>'
    '<tr><td class="stat-label">Market Cap</td><td class="stat-value">$400.2B</td></tr>'
    '<tr><td class="stat-label">Forward P/E</td><td class="stat-value">98.9</td></tr>'
    '<tr><td class="stat-label">Total Revenue (TTM)</td><td class="stat-value">$12.45B</td></tr>'
    '<tr><td class="stat-label">52-Week Low</td><td class="stat-value">$139.57</td></tr>'
    '<tr><td class="stat-label">52-Week High</td><td class="stat-value">$503.50</td></tr>'
    '<tr><td class="stat-label">Analyst Consensus</td><td class="stat-value">Buy (54 analysts)</td></tr>'
    '<tr><td class="stat-label">Analyst Target Mean</td><td class="stat-value">$433.59</td></tr>'
    '</table>'
    '<div class="stats-card-note">Price refreshes live · All other figures as of Dec 18, 2026</div></div>'
)

# insert stats card after the second paragraph (company explainer)
if len(html_paras) >= 2:
    html_paras = html_paras[:2] + [stats] + html_paras[2:]
else:
    html_paras = [stats] + html_paras

body_html = "".join(html_paras)

links = [
    {"label": "Palo Alto Networks press release: to acquire Clutch Security (Dec. 17, 2026) →",
     "url": "https://www.paloaltonetworks.com/company/press/2026/palo-alto-networks-to-acquire-clutch-security-to-discover-and-secure-all-ai-agent-identities-across-the-enterprise"},
    {"label": "Palo Alto Networks blog: Securing the Expanding Reach of AI Agents (Anand Oswal, Dec. 17) →",
     "url": "https://www.paloaltonetworks.com/blog/ai-security/prisma-airs-clutch-security/"},
    {"label": "Clutch Security research: One Laptop, Four Agents, 88 Credentials (July 30, 2026) →",
     "url": "https://clutch.security/blog/one-laptop-four-agents-88-credentials"},
    {"label": "Calcalist: Palo Alto to buy Clutch Security in reported $500M deal →",
     "url": "https://www.calcalistech.com/ctechnews/article/46krmv61s"},
    {"label": "TechCrunch: Palo Alto in talks to buy Clutch for $500M — cash plus milestones, ~$10M ARR →",
     "url": "https://techcrunch.com/2026/11/05/palo-alto-networks-in-talks-to-buy-ai-agent-security-startup-clutch-for-500m/"},
    {"label": "Globes: price high against the ~$30M Clutch has raised →",
     "url": "https://en.globes.co.il/en/article-Palo-Alto-Networks-1001568060"},
    {"label": "SecurityWeek: Palo Alto confirms Clutch deal following reported $500M talks →",
     "url": "https://www.securityweek.com/palo-alto-networks-confirms-clutch-security-deal-following-reported-500m-talks/"},
    {"label": "Palo Alto Networks Q1 FY2027 earnings release (SEC 8-K exhibit 99.1, Nov. 18, 2026) →",
     "url": "https://www.sec.gov/Archives/edgar/data/1327567/000132756726000030/ex991q127earningsrelease.htm"},
    {"label": "Palo Alto Networks FY2026 10-K acquisitions note: CyberArk, Chronosphere, Koi, Portkey →",
     "url": "https://www.sec.gov/Archives/edgar/data/1327567/000132756726000023/R16.htm"},
    {"label": "Okta press release: definitive agreement to acquire Permiso Security (July 30, 2026) →",
     "url": "https://www.okta.com/newsroom/press-releases/okta-signs-definitive-agreement-to-acquire-permiso-security/"},
    {"label": "VentureBeat: CrowdStrike is betting $43.9B on AI agent security — survey of buyer habits →",
     "url": "https://venturebeat.com/security/crowdstrike-is-betting-43-9-billion-on-ai-agent-security-but-most-companies-rely-on-microsoft-openai-and-anthropic"},
    {"label": "Schaeffer's: Palo Alto stock lifts cybersecurity sector after BofA and Wells Fargo notes →",
     "url": "https://www.schaeffersresearch.com/content/news/2026/12/18/palo-alto-networks-stock-lifts-cybersecurity-sector-after-bull-notes"},
    {"label": "Calcalist: Palo Alto's sixth Israeli acquisition of 2026 →",
     "url": "https://www.calcalistech.com/ctechnews/article/sbr3m9o7j"},
    {"label": "CrowdStrike–Zscaler Rule 425 filing (SEC, Dec. 17, 2026): Nov. 23 announcement, ~$43.9B →",
     "url": "https://www.sec.gov/Archives/edgar/data/1713683/000110465926138010/tm2630454d24_425.htm"},
]

tags = ["panw", "palo-alto-networks", "clutch-security", "non-human-identity",
        "machine-identity", "ai-agent-security", "prisma-airs", "idira", "cyber"]

article = {
    "slug": SLUG,
    "title": title,
    "subtitle": subtitle,
    "summary": summary,
    "ticker": "PANW",
    "tickerName": "Palo Alto Networks, Inc.",
    "company": "Palo Alto Networks, Inc.",
    "sector": "cyber",
    "sentiment": "neutral",
    "date": "2026-12-19T17:15:00Z",
    "price": 487.45,
    "featured": False,
    "premium": False,
    "image": {
        "src": f"/img/articles/{SLUG}.jpg",
        "fit": "cover",
        "caption": "Four clockwork agents walk out of a developer's laptop, each hauling a ring of keys, tracing the credentials they use to the vaults behind them. Image: The Signal / AI-generated.",
        "alt": "Ink and watercolour illustration from overhead: four small clockwork brass robots march out of an open laptop screen hauling a ring of burnt-orange keys on chains across a cable-strewn desk to a seated analyst holding a magnifying glass, chains running behind him to steel vault doors, a reel-to-reel mainframe cabinet and blank dashboard panels, in concrete grey, cream, burnt orange and dusty blue washes over heavy cross-hatching on a dark ground."
    },
    "tags": tags,
    "links": links,
    "meta": {
        "author": "Charles Osi",
        "estimatedReadTime": "4 min",
        "keyMetrics": {
            "Price": 487.45,
            "Market Cap": "$400.2B",
            "Forward P/E": 98.91,
            "Total Revenue (TTM)": "$12.45B",
            "52-Week Low": 139.57,
            "52-Week High": 503.5,
            "Analyst Consensus": "Buy (54 analysts)",
            "Analyst Target Mean": 433.59,
        },
        "editorialTags": ["panw", "palo-alto-networks", "clutch-security", "ai-agent-security", "non-human-identity", "cyber"],
        "seoKeywords": [
            "Palo Alto Networks PANW",
            "Clutch Security acquisition",
            "non-human identity security",
            "AI agent security",
            "Prisma AIRS",
            "Idira identity security",
        ],
    },
    "bodyHtml": body_html,
}

if OUT.exists():
    raise SystemExit(f"ABORT: {OUT} already exists")
OUT.write_text(json.dumps(article, ensure_ascii=False, indent=1) + "\n")
data = json.loads(OUT.read_text())
body = data["bodyHtml"]
assert chr(92) + chr(34) not in body, "escaped-quote corruption in bodyHtml"
words = re.sub(r"<[^>]+>", " ", body).split()
print("WROTE", OUT)
print("title:", title)
print("body words (text only):", len(words))
print("stats-card in body:", body.count("stats-card"))
print("disclosure:", body.count('class="disclosure"'))
print("dollar amounts in body:", re.findall(r"\$\d[\d,\.]*", body))
