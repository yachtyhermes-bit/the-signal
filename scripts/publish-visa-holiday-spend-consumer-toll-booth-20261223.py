#!/usr/bin/env python3
"""Assemble articles/posts/visa-holiday-spend-consumer-toll-booth-2026.json
from the Gemini 3.8 Flash writer draft (/tmp/draft-visa-holiday-spend-consumer-toll-booth-2026.md).

Prose is verbatim from the draft. Integrity fixes ONLY (no voice changes):
  1. "real holiday volume grew just 1.7%" -> "real holiday spending grew about 1.7%"
     (Visa's economist put inflation-adjusted SPENDING at ~1.7%; the number is a spend measure, not volume).
  2. "As principal economist Michael Brown pointed out" -> "As Visa's principal US economist Michael Brown pointed out"
     (quote-attribution title must carry the employer and match the release byline).
"""
import json, pathlib, re, sys

ROOT = pathlib.Path('/home/chino/thesignal')
SLUG = 'visa-holiday-spend-consumer-toll-booth-2026'
DRAFT = pathlib.Path('/tmp/draft-' + SLUG + '.md')

FIXES = [
    ("Once you strip out price increases, real holiday volume grew just 1.7%.",
     "Once you strip out price increases, real holiday spending grew about 1.7%."),
    ("As principal economist Michael Brown pointed out",
     "As Visa\u2019s principal US economist Michael Brown pointed out"),
    # prose-lint gate: 39-word sentence -> split at the comma pairs
    ("Visa takes roughly 30 basis points of the transaction just to clear and settle the funds in under a second.",
     "Visa takes roughly 30 basis points of the transaction. Then it clears and settles the funds in under a second."),
    # prose-lint gate: 7-sentence paragraph -> split
    ("That is a capex footprint of roughly 3.6% of sales. For Visa,",
     "That is a capex footprint of roughly 3.6% of sales.\n\nFor Visa,"),
    # prose-lint gate: 8-sentence bear paragraph -> split
    ("benchmark rates above 4.00%. More critically,",
     "benchmark rates above 4.00%.\n\nMore critically,"),
]

STATS_CARD = (
    '<div class="stats-card"><div class="stats-card-title">The Numbers That Matter</div>'
    '<table class="stats-table">'
    '<tr><td class="stat-label">Price <span class="stats-live-badge">LIVE</span></td>'
    '<td class="stat-value" data-live-ticker="V" data-live-field="price">$440.76</td></tr>'
    '<tr><td class="stat-label">Market Cap</td><td class="stat-value">$822B</td></tr>'
    '<tr><td class="stat-label">Forward P/E</td><td class="stat-value">25.7</td></tr>'
    '<tr><td class="stat-label">Total Revenue (TTM)</td><td class="stat-value">$45.9B</td></tr>'
    '<tr><td class="stat-label">52-Week Low</td><td class="stat-value">$293.89</td></tr>'
    '<tr><td class="stat-label">52-Week High</td><td class="stat-value">$442.23</td></tr>'
    '<tr><td class="stat-label">Analyst Consensus</td><td class="stat-value">Strong Buy (38 analysts)</td></tr>'
    '<tr><td class="stat-label">Analyst Target Mean</td><td class="stat-value">$460.55</td></tr>'
    '</table><div class="stats-card-note">Price refreshes live \u00b7 All other figures as of Dec 23, 2026</div></div>'
)

DISCLOSURE = '<p class="disclosure">Disclosure: The Signal holds no position in V. Positions may change. This is not financial advice.</p>'

LINKS = [
    {"label": "Visa: U.S. Holiday Spending Grew 5.0% Over the 2026 Season (Retail Spend Monitor, Dec. 22, 2026) \u2014 online +9.8%, in-store +3.2%, the 71.1%/28.9% channel split, category growth, and the Michael Brown and Lisa Ellis quotes \u2192",
     "url": "https://corporate.visa.com/en/sites/visa-perspectives/newsroom/vca-2026-retail-spend-monitor.html"},
    {"label": "Visa: 2026 Holiday Spending Shift Survey (Oct. 30, 2026) \u2014 the 54% of U.S. adults who have used AI for at least one shopping task (up from 47%), and the 23% willing to let generative AI handle a payment \u2192",
     "url": "https://corporate.visa.com/en/sites/visa-perspectives/newsroom/secret-santai-visa-survey-finds-americans-turning-to-ai-for-holiday-help.html"},
    {"label": "Visa: fiscal fourth-quarter and full-year 2026 earnings release (Oct. 27, 2026) \u2014 $45.9 billion of fiscal 2026 revenue, +15%, GAAP net income of $23.5 billion, client incentives up 21% in the quarter, and the $469 million interchange litigation provision \u2192",
     "url": "https://www.sec.gov/Archives/edgar/data/1403161/000140316126000126/q42026earningsrelease.htm"},
    {"label": "Visa: fiscal 2026 Form 10-K (filed Nov. 5, 2026) \u2014 355 billion Visa-branded transactions, $18 trillion of payments and cash volume, 14,000-plus financial institutions, and $1.67 billion of capital expenditures \u2192",
     "url": "https://www.sec.gov/Archives/edgar/data/1403161/000140316126000134/v-20260930.htm"},
    {"label": "Mastercard SpendingPulse: U.S. Holiday Retail Sales Rise 5.7% (Dec. 22, 2026) \u2014 Nov. 1 to Dec. 20, excluding gasoline and autos, against Mastercard\u2019s own 5.5% forecast \u2192",
     "url": "https://www.businesswire.com/news/home/20261222042301/en/Mastercard-SpendingPulse-U.S.-Holiday-Retail-Sales-Rise-5.7-Fueled-by-Strong-Tech-Spending"},
    {"label": "Fox Business, Dec. 22, 2026 \u2014 Visa economist Michael Brown on inflation-adjusted growth of about 1.7%, the 11% November drop in gasoline prices, and why AI agents still research instead of buy \u2192",
     "url": "https://www.foxbusiness.com/economy/holiday-spending-doubled-last-years-pace-heres-where-americans-spent-most"},
    {"label": "Payments Dive: Visa, Mastercard face possible trial over $38 billion swipe-fee settlement (Nov. 17, 2026) \u2014 the 10-basis-point cut, the 1.25% cap, the end of Honor All Cards, and more than a thousand objections \u2192",
     "url": "https://www.paymentsdive.com/news/visa-mastercard-face-possible-trial/874834/"},
    {"label": "Payments Dive: the Justice Department\u2019s debit monopolization case against Visa \u2014 the allegations, the denied motion to dismiss, and the discovery schedule running into 2027 \u2192",
     "url": "https://www.paymentsdive.com/news/visa-delivers-6m-documents-to-doj/829168/"},
    {"label": "CNBC: core inflation accelerates to a three-year high (Dec. 23, 2026) \u2014 core PCE at 3.4%, headline at 3.8%, and the Fed\u2019s September and December hikes to 4.00%\u20134.25% \u2192",
     "url": "https://www.cnbc.com/2026/12/23/pce-inflation-november.html"},
    {"label": "StockAnalysis: Visa (V) price and valuation snapshot \u2014 the Dec. 23, 2026 record close, the trailing and forward multiples, and the analyst target mean \u2192",
     "url": "https://stockanalysis.com/stocks/v/"},
]

KEY_METRICS = {
    "Price": 440.76,
    "Market Cap": "$822B",
    "Forward P/E": "25.7",
    "Total Revenue (TTM)": "$45.9B",
    "52-Week Low": 293.89,
    "52-Week High": 442.23,
    "Analyst Consensus": "Strong Buy (38 analysts)",
    "Analyst Target Mean": 460.55,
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
            changes.append(old[:70])
        else:
            print('NOTE: fix target not present -> ' + old[:70])

    out = []
    for block in re.split(r'\n\s*\n', fixed):
        block = block.strip()
        if block:
            out.append('<p>' + block.replace('\n', ' ') + '</p>')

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
    print('body words: ' + str(words))

    art = {
        "slug": SLUG,
        "title": meta['TITLE'],
        "subtitle": meta['SUBTITLE'],
        "summary": meta['SUMMARY'],
        "ticker": "V",
        "tickerName": "Visa Inc.",
        "company": "Visa Inc.",
        "sector": "fintech",
        "sentiment": "neutral",
        "date": "2026-12-23T22:00:00Z",
        "price": 440.76,
        "featured": False,
        "premium": False,
        "image": {
            "src": "/img/articles/" + SLUG + ".jpg",
            "fit": "cover",
            "caption": "A river of shopping carts rolls through a brass toll gate in a mid-century switchboard hall. Visa takes roughly 30 basis points of the volume it carries. Image: The Signal / AI-generated.",
            "alt": "Ink and watercolour illustration of a vast mid-century toll-gate hall: brass lever banks and vacuum-tube routing tables line the walls, a queue of wire shopping carts heaped with wrapped parcels passes between riveted cast-iron bollards, and in the foreground one blank white payment card slides through a brass slot in a toll housing bolted to an iron pedestal, in concrete grey, cream, burnt orange and dusty blue.",
        },
        "tags": ["V", "Visa", "holiday spending", "Retail Spend Monitor", "payment network", "toll booth",
                 "Mastercard", "interchange", "swipe fees", "DOJ antitrust", "client incentives",
                 "fintech", "AI shopping", "consumer spending"],
        "links": LINKS,
        "meta": {
            "author": "Charles Osi",
            "estimatedReadTime": str(max(1, round(words / 220))) + " min",
            "keyMetrics": KEY_METRICS,
            "editorialTags": ["visa", "v", "holiday-spending", "retail-spend-monitor", "payment-network",
                              "toll-booth", "interchange-settlement", "client-incentives", "fintech",
                              "consumer-spending", "ai-shopping"],
            "seoKeywords": ["Visa stock", "V stock", "Visa holiday spending 2026", "Visa Retail Spend Monitor",
                            "Visa client incentives", "Visa interchange settlement", "Visa fiscal 2027 outlook",
                            "Visa vs Mastercard holiday sales", "Visa AI shopping survey"],
            "relatedTickers": ["MA", "PYPL", "COIN"],
            "sourceLinks": [l["url"] for l in LINKS],
        },
        "bodyHtml": body_html,
    }

    dest = ROOT / 'articles' / 'posts' / (SLUG + '.json')
    dest.write_text(json.dumps(art, indent=2, ensure_ascii=False) + chr(10))
    print('wrote ' + str(dest))
    print('  title: ' + art["title"])
    print('  body:  ' + str(words) + ' words, read time ' + art["meta"]["estimatedReadTime"])
    print('  paragraphs: ' + str(body_html.count("<p>")) + ', h2: ' + str(body_html.count("<h2>")))
    print('  links: ' + str(len(art["links"])))
    print('  integrity fixes applied: ' + str(len(changes)))
    for c in changes:
        print('    - ' + c)


if __name__ == '__main__':
    main()
