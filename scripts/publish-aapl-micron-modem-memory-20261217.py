#!/usr/bin/env python3
"""Assemble articles/posts/aapl-micron-modem-memory-us-supply-chain-2026.json
from the Gemini 3.8 Flash writer draft (/tmp/draft-aapl-micron-modem-memory-us-supply-chain-2026.md).

Prose is verbatim from the draft. Integrity fixes ONLY (each one removes an unsupported or
imprecise claim; no voice changes):
  1. "carried by over a billion people" -> dropped: no linked source for the installed-base figure.
  2. "For fifteen years, it bought the cellular modem ... from Qualcomm" -> "For more than a decade"
     (Qualcomm's modem era runs 2011-2025, and Intel supplied some models 2016-2020).
  3. "$600 billion American Manufacturing Program" -> "$600 billion U.S. commitment through its
     American Manufacturing Program" (the release separates the program from the $600B commitment).
  4. Gross-margin slide: note the September quarter leaned on ~1pt of tariff refunds (CFO: ex-refunds,
     both quarters down about a point sequentially, primarily on higher memory costs).
  5. "documented history of multi-year development delays" -> "documented history of missed deadlines"
     (2024 target -> Feb 2025 ship is about one year, not multi-year).
"""
import json, pathlib, re, sys
from datetime import datetime, timezone

ROOT = pathlib.Path('/home/chino/thesignal')
SLUG = 'aapl-micron-modem-memory-us-supply-chain-2026'
DRAFT = pathlib.Path(f'/tmp/draft-{SLUG}.md')

FIXES = [
    ("the iPhones, Macs, and watches carried by over a billion people, powering them with its own A-series and M-series processors",
     "the iPhones, Macs, and watches that run on its own A-series and M-series processors"),
    ("For fifteen years, it bought the cellular modem",
     "For more than a decade, it bought the cellular modem"),
    ("folding into Apple\u2019s broader $600 billion American Manufacturing Program alongside deals with Broadcom and Intel",
     "folding into Apple\u2019s broader $600 billion U.S. commitment through its American Manufacturing Program, alongside deals with Broadcom and Intel"),
    ("Gross margin slid from 50.06% in the June quarter down to 47.89% in September, with management guiding holiday margins down to a range of 45% to 46%.",
     "Gross margin slid from 50.06% in the June quarter to 47.89% in September, a quarter that leaned on about a point of tariff refunds. Management then guided holiday margins down to a range of 45% to 46%."),
    ("while Apple\u2019s modem team has a documented history of multi-year development delays",
     "while Apple\u2019s modem team has a documented history of missed deadlines"),
    ("Apple\u2019s modem team has a documented history of multi-year development delays",
     "Apple\u2019s modem team has a documented history of missed deadlines"),
]

STATS_CARD = (
    '<div class="stats-card"><div class="stats-card-title">The Numbers That Matter</div>'
    '<table class="stats-table">'
    '<tr><td class="stat-label">Price <span class="stats-live-badge">LIVE</span></td>'
    '<td class="stat-value" data-live-ticker="AAPL" data-live-field="price">$326.57</td></tr>'
    '<tr><td class="stat-label">Market Cap</td><td class="stat-value">$4.76T</td></tr>'
    '<tr><td class="stat-label">Forward P/E</td><td class="stat-value">30.9x</td></tr>'
    '<tr><td class="stat-label">Total Revenue (TTM)</td><td class="stat-value">$478.8B</td></tr>'
    '<tr><td class="stat-label">Gross Margin</td><td class="stat-value">47.9%</td></tr>'
    '<tr><td class="stat-label">52-Week Low</td><td class="stat-value">$243.42</td></tr>'
    '<tr><td class="stat-label">52-Week High</td><td class="stat-value">$360.83</td></tr>'
    '<tr><td class="stat-label">Analyst Consensus</td><td class="stat-value">Buy (38 analysts)</td></tr>'
    '<tr><td class="stat-label">Analyst Target Mean</td><td class="stat-value">$350.33</td></tr>'
    '</table><div class="stats-card-note">Price refreshes live \u00b7 All other figures as of Dec 17, 2026</div></div>'
)

DISCLOSURE = '<p class="disclosure">Disclosure: The Signal holds no position in AAPL. Positions may change. This is not financial advice.</p>'

LINKS = [
    {"label": "Apple Newsroom, Dec. 16, 2026 \u2014 Micron and Apple expand partnership with American-made memory: the ~$8.5 billion in direct financial commitments for memory product purchases from Manassas, 1-alpha LPDDR5X, production 2028 beyond 2030, and John Ternus's quote \u2192",
     "url": "https://www.apple.com/newsroom/2026/12/micron-and-apple-expand-partnership-with-american-made-memory/"},
    {"label": "Micron, Dec. 16, 2026 \u2014 the same release from the other side of the table: >$1 billion Manassas expansion, >$3.5 billion in Virginia, >3,100 jobs, >$250 billion U.S. commitment, Sanjay Mehrotra's quote \u2192",
     "url": "https://micron.gcs-web.com/news-releases/news-release-details/micron-and-apple-expand-partnership-american-made-memory"},
    {"label": "Reuters, Dec. 16, 2026 \u2014 the companies did not specify the period covered by the $8.5 billion; more than $850 billion of combined U.S. commitments; Micron's $250 billion runs through 2035 \u2192",
     "url": "https://www.aol.com/articles/micron-apple-sign-8-5-142019000.html"},
    {"label": "9to5Mac, Dec. 16, 2026 \u2014 C1 in the iPhone 16e (2025), C2 in the iPhone 18 Pro and Duo (2026), and the curious case of the U.S. iPhone 18 Pro Max still carrying a Qualcomm modem \u2192",
     "url": "https://9to5mac.com/2026/12/16/apple-5g-modem-memory-micron-virginia/"},
    {"label": "Tom's Hardware, Dec. 16, 2026 \u2014 the caveats: 1-alpha debuted in 2021 and is two generations behind 1-gamma; no capacity, data-rate or power figures disclosed; not specified whether all $8.5 billion is LPDDR5X \u2192",
     "url": "https://www.tomshardware.com/pc-components/dram/apple-to-procure-american-made-memory-from-micron-starting-in-2028-and-beyond-2030-companies-announce-usd8-5-billion-deal"},
    {"label": "MacRumors, Sept. 18, 2026 \u2014 TechInsights teardown confirms Qualcomm's Snapdragon X80 inside the U.S. version of the iPhone 18 Pro Max \u2192",
     "url": "https://www.macrumors.com/2026/09/18/iphone-18-pro-max-us-qualcomm-x80/"},
    {"label": "MacRumors, Nov. 16, 2023 \u2014 Apple's in-house modem slips again: the original 2024 target, the missed spring 2025 date, and a launch pushed to the end of 2025 or early 2026 \u2192",
     "url": "https://www.macrumors.com/2023/11/16/apple-in-house-5g-modem-delays/"},
    {"label": "Qualcomm FY2026 Form 10-K \u2014 Apple and Samsung each comprised 10% or more of revenue, and the risk factor that Apple \"will primarily use its own internally developed modem products\" \u2192",
     "url": "https://www.sec.gov/Archives/edgar/data/804328/000080432826000128/qcom-20260927.htm"},
    {"label": "Qualcomm Q4 FY2026 earnings call transcript, Nov. 4, 2026 \u2014 CEO Cristiano Amon on \"the loss of Apple as a customer\" being fully in the plan, and CFO Akash Palkhiwala on the Apple product ramp-down \u2192",
     "url": "https://s204.q4cdn.com/645488518/files/content_files/Q4FY26-Earnings-Conference-Call_Transcript_11-5-26_Final.pdf"},
    {"label": "Apple Q4 FY2026 earnings call transcript, Nov. 2, 2026 \u2014 the 47.9% gross margin, the 45%-46% December guide, \"memory pricing... unprecedented,\" and the $33 billion jump in manufacturing purchase obligations \u2192",
     "url": "https://stockanalysis.com/stocks/aapl/transcripts/702819-q4-2026/"},
]

KEY_METRICS = {
    "Price": 326.57,
    "Market Cap": "$4.76T",
    "Forward P/E": "30.9x",
    "Total Revenue (TTM)": "$478.8B",
    "Gross Margin": "47.9%",
    "52-Week Low": 243.42,
    "52-Week High": 360.83,
    "Analyst Consensus": "Buy (38 analysts)",
    "Analyst Target Mean": 350.33,
}


def main():
    raw = DRAFT.read_text()
    header, _, body_md = raw.partition('---BODY---')
    meta = {}
    for line in header.splitlines():
        if line.startswith(('TITLE:', 'SUBTITLE:', 'SUMMARY:')):
            k, _, v = line.partition(':')
            meta[k] = v.strip()

    fixed = body_md.strip()
    changes = []
    for old, new in FIXES:
        if old in fixed:
            fixed = fixed.replace(old, new)
            changes.append(old[:60])
        else:
            print('NOTE: fix target not present -> ' + old[:60])

    out, paras = [], []
    for block in re.split(r'\n\s*\n', fixed):
        block = block.strip()
        if not block:
            continue
        if block.startswith('## '):
            if paras:
                out.extend(f'<p>{p}</p>' for p in paras)
                paras = []
            out.append(f'<h2>{block[3:].strip()}</h2>')
        else:
            paras.append(block)
    if paras:
        out.extend(f'<p>{p}</p>' for p in paras)

    pcount = 0
    with_card = []
    for block in out:
        with_card.append(block)
        if block.startswith('<p>'):
            pcount += 1
            if pcount == 3:
                with_card.append(STATS_CARD)
    with_card.append(DISCLOSURE)
    body_html = ''.join(with_card)

    if chr(92) + '"' in body_html:
        sys.exit('ABORT: literal backslash-quote in bodyHtml (pitfall 50)')

    words = len(re.sub(r'<[^>]+>', ' ', body_html).split())
    print(f'body words: {words}')

    art = {
        "slug": SLUG,
        "title": meta['TITLE'],
        "subtitle": meta['SUBTITLE'],
        "summary": meta['SUMMARY'],
        "ticker": "AAPL",
        "tickerName": "Apple Inc.",
        "company": "Apple Inc.",
        "sector": "mega-cap",
        "sentiment": "neutral",
        "date": datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:00:00Z'),
        "price": 326.57,
        "featured": False,
        "premium": False,
        "image": {
            "src": f"/img/articles/{SLUG}.jpg",
            "fit": "cover",
            "caption": "Two gloved hands hold a silicon wafer in a cleanroom \u2014 the memory Apple wants made in Virginia. Image: The Signal / AI-generated.",
            "alt": "Editorial photograph of two blue-gloved hands in white cleanroom sleeves holding a circular silicon wafer by its rim against a plain concrete wall, soft window light and shallow depth of field.",
        },
        "tags": ["AAPL", "Apple", "Micron", "LPDDR5X", "5G modems", "Qualcomm", "Manassas",
                 "Virginia", "American Manufacturing Program", "memory", "DRAM", "supply chain",
                 "mega-cap", "Made in America"],
        "links": LINKS,
        "meta": {
            "author": "The Signal Editorial",
            "estimatedReadTime": f"{max(1, round(words / 220))} min",
            "keyMetrics": KEY_METRICS,
            "editorialTags": ["aapl", "apple", "micron", "lpddr5x", "modem", "qualcomm", "c2",
                              "manassas", "virginia", "american-manufacturing-program",
                              "memory-pricing", "gross-margin", "supply-chain"],
            "seoKeywords": ["Apple stock", "AAPL stock", "Apple Micron deal", "Apple 5G modem",
                            "Apple C2 modem", "Micron Manassas LPDDR5X", "Apple gross margin memory costs",
                            "Apple Qualcomm modem", "Apple $8.5 billion Micron"],
            "relatedTickers": ["MU", "AVGO", "TSM"],
            "sourceLinks": [l["url"] for l in LINKS],
        },
        "bodyHtml": body_html,
    }

    dest = ROOT / 'articles' / 'posts' / f'{SLUG}.json'
    dest.write_text(json.dumps(art, indent=2, ensure_ascii=False) + chr(10))
    print(f'wrote {dest}')
    print(f'  title: {art["title"]}')
    print(f'  date:  {art["date"]}')
    print(f'  body:  {words} words, read time {art["meta"]["estimatedReadTime"]}')
    print(f'  paragraphs: {body_html.count("<p>")}, h2: {body_html.count("<h2>")}')
    print(f'  links: {len(art["links"])}')
    print('  integrity fixes applied:')
    for c in changes:
        print(f'    - {c}')


if __name__ == '__main__':
    main()
