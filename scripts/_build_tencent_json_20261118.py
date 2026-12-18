import json, os, io

SLUG = "tencent-ai-capex-free-cash-flow-2026"
PATH = "articles/posts/%s.json" % SLUG

title = "Tencent Shows What Paying the AI Bill Does to a Mega-Cap P&L"
subtitle = "Tripled capex and negative cash flow reveal the hidden cost of China's computing race."
summary = ("Tencent reported its first operating profit decline in years as capital spending surged 225% "
           "to secure artificial intelligence hardware. Deeply negative free cash flow and tightening "
           "export curbs now test whether the tech giant can convert massive inference demand into cash.")

paras = [
 "For two years, the technology sector treated artificial intelligence as pure upside. Tencent just handed the market the receipt.",
 "American tech giants boast about capital spending on earnings calls. The Chinese internet giant became the first mega-cap platform to show what paying the hardware bill does to a mature balance sheet. The numbers are jarring. They permanently change how investors must evaluate the entire sector.",
 "To understand Tencent, look at how modern China operates. If you buy groceries, split a dinner tab, or message a friend in Shanghai, you open WeChat. Over 1.4 billion people touch the app every day.",
 "The company mints money by publishing blockbuster video games, taking a cut of mobile transactions, and selling digital ads across its massive network. It acts as the front door to the Chinese internet.",
 "Behind that consumer interface sits one of China's largest enterprise clouds. In the AI ecosystem, there are two distinct workloads: training and inference. Think of training as building an electric grid from scratch, while inference is simply flipping on a light switch. Training requires top-tier silicon, massive clusters, and immense power. Running inference is vastly cheaper. Tencent is caught directly between those two economic realities.",

 "@@CARD@@",

 "In the third quarter, Tencent's revenue grew 8% to RMB207.3 billion, missing analyst expectations even as net profit edged past them. But the real shock landed inside the cost structure. Capital expenditure payments surged 225% to RMB65.1 billion as Tencent scrambled to secure computing capacity.",
 "That spending triggered Tencent's first operating profit decline in years: non-IFRS operating profit fell 6% to RMB68.1 billion as the margin dropped to 33%. Excluding new AI investments, operating profit would have climbed 8% with stable 40% margins. Roughly RMB15 billion of quarterly operating profit vanished directly into server racks.",
 "The cash drain hit immediately. Free cash flow plunged to negative RMB69.1 billion, marking the company's second straight quarterly outflow. A pristine balance sheet holding over RMB102 billion in net cash a year ago flipped into net debt of RMB13.7 billion.",
 "Non-current prepayments swelled to RMB162.9 billion from RMB24.5 billion at the end of last year, capacity bought before the chips arrive. A business built on frictionless software margins suddenly took on the heavy financial burden of an industrial manufacturer.",
 "This cash sprint arrives as Washington tightens the screws. New export curbs require licenses for advanced semiconductor shipments to regional hubs like Malaysia and Thailand, aiming to block Chinese access to foreign data centers. President Martin Lau conceded these limits will likely slow the development of Tencent's next frontier model.",
 "Yet Chief Strategy Officer James Mitchell argued the rules will not dent cloud revenue because the unit primarily runs inference. By the company's count, its WorkBuddy assistant already handles 100 trillion tokens a day for 10 million users, running on cheaper domestic silicon.",
 "This dynamic dictates whether the stock can recover. Shares trade near their 52-week lows at roughly 11 times forward earnings, about 42% below the 52-week high. The equity will not re-rate on artificial intelligence hype. It re-rates solely on free cash flow turning positive again.",
 "Management insists capital spending is currently at peak levels and will taper after 2027 as prepayments ease. If compute prepayments unwind and cloud revenue maintains its 35% growth clip, operating cash flow will quickly swamp capex. At that point, an 11-times multiple on a recovering cash machine becomes an undeniable bargain.",
 "Short sellers counter that the multiple is a classic value trap. Capex is guided to hover near peak levels through 2027, just as the cash engines funding it run out of steam. Revenue growth decelerated, international gaming fell 9%, social revenue slipped 1%, and paid subscriptions shrank 5%.",
 "Relying on domestic silicon is an unproven gamble. Huawei lacks the capacity to meet domestic chip demand, while China's leading accelerator firms generated just a fraction of Nvidia's scale last year. If Tencent is forced to buy second-rate hardware while cloud prices crater, that missing operating profit is not a high-return investment. It is an unrecoverable corporate subsidy.",
 "Watch the non-current prepayment line on the balance sheet next quarter for the first sign that this cash drain is cresting. If those outflows decline, the equity can begin its turnaround. Until capital spending stops eating operating profit alive, Tencent remains an expensive lesson in the true price of intelligence.",
]

disclosure = '<p class="disclosure">Disclosure: The Signal holds no position in TCEHY. Positions may change. This is not financial advice.</p>'

stats_card = (
 '<div class="stats-card"><div class="stats-card-title">The Numbers That Matter</div>'
 '<table class="stats-table">'
 '<tr><td class="stat-label">Price</td><td class="stats-value">$47.27</td></tr>'
 '<tr><td class="stat-label">Market Cap</td><td class="stats-value">~$426B</td></tr>'
 '<tr><td class="stat-label">Forward P/E</td><td class="stats-value">11.0</td></tr>'
 '<tr><td class="stat-label">Total Revenue (TTM)</td><td class="stats-value">RMB788.5B</td></tr>'
 '<tr><td class="stat-label">52-Week Low</td><td class="stats-value">$45.20</td></tr>'
 '<tr><td class="stat-label">52-Week High</td><td class="stats-value">$82.47</td></tr>'
 '<tr><td class="stat-label">Analyst Consensus</td><td class="stats-value">Strong Buy (41 analysts)</td></tr>'
 '<tr><td class="stat-label">Analyst Target Mean</td><td class="stats-value">$81.66</td></tr>'
 '</table>'
 '<div class="stats-card-note">US ADR basis &middot; price at the November 17 close &middot; '
 'target mean converted from the Hong Kong line</div></div>'
)

parts = []
for p in paras:
    parts.append(stats_card if p == "@@CARD@@" else "<p>%s</p>" % p)
parts.append(disclosure)
body = "\n".join(parts)

key_metrics = {
    "Price": "$47.27",
    "Market Cap": "~$426B",
    "Forward P/E": "11.0",
    "Total Revenue (TTM)": "RMB788.5B",
    "52-Week Low": "$45.20",
    "52-Week High": "$82.47",
    "Analyst Consensus": "Strong Buy (41 analysts)",
    "Analyst Target Mean": "$81.66",
}

links = [
 {"label": "Tencent 2026 third-quarter results (18 Nov 2026)", "url": "https://www.prnewswire.com/apac/news-releases/tencent-announces-2026-third-quarter-results-302943839.html"},
 {"label": "Tencent 3Q2026 results release (PDF)", "url": "https://www.tencent.com/wp-content/uploads/2026/11/Tencent-Announces-2026-Third-Quarter-Results.pdf"},
 {"label": "Reuters: Tencent says new US chip curbs won't hurt cloud revenue, may slow model training", "url": "https://www.investing.com/news/stock-market-news/tencent-quarterly-revenue-growth-slows-cloud-unit-benefits-from-ai-demand-5035220"},
 {"label": "BIS: rule addressing remote access to advanced AI chips (16 Nov 2026)", "url": "https://www.bis.gov/press-release/bis-issues-rule-addressing-remote-access-american-super-intelligence-technology"},
 {"label": "Caixin: China's chipmakers have yet to catch up to Nvidia", "url": "https://www.caixinglobal.com/2026-11-18/commentary-despite-ai-boom-chinas-chipmakers-have-yet-to-catch-up-to-nvidia-102506277.html"},
 {"label": "GuruFocus: Tencent faces downgrade as AI investments hit earnings forecast", "url": "https://www.gurufocus.com/news/9029766/tencent-0700-faces-downgrade-as-ai-investments-impact-earnings-forecast"},
 {"label": "Investing.com: Prosus shares tumble after Tencent's revenue, operating profit miss", "url": "https://uk.investing.com/news/stock-market-news/prosus-shares-tumble-after-tencents-revenue-operating-profit-miss-4990049"},
]

doc = {
 "slug": SLUG,
 "title": title,
 "subtitle": subtitle,
 "summary": summary,
 "ticker": "TCEHY",
 "tickerName": "TCEHY",
 "company": "Tencent Holdings Limited",
 "sector": "mega-cap",
 "sentiment": "mixed",
 "date": "2026-11-18T15:00:00Z",
 "price": 47.27,
 "featured": False,
 "premium": False,
 "tags": ["Tencent", "TCEHY", "0700.HK", "AI capex", "free cash flow", "Hunyuan", "inference vs training", "export controls", "China tech", "WeChat", "cloud computing", "operating margin"],
 "links": links,
 "bodyHtml": body,
 "meta": {
   "author": "Charles Osi",
   "estimatedReadTime": "5 min",
   "keyMetrics": key_metrics,
   "relatedTickers": ["NVDA", "AMZN", "MSFT"],
   "seoKeywords": [
     "Tencent Q3 2026 results", "TCEHY stock", "Tencent capex 225%",
     "Tencent free cash flow negative", "Tencent net debt", "Hunyuan 4 Flash",
     "Tencent cloud revenue growth", "China AI chip export controls",
     "Tencent operating margin decline", "WeChat monthly active users",
     "inference costs AI"
   ],
   "editorialTags": ["tencent", "tcehy", "mega-cap", "ai-capex", "china"],
   "youtubeIds": []
 },
 "image": {
   "src": "/img/articles/%s.jpg" % SLUG,
   "fit": "cover",
   "caption": "A street vendor in a southern Chinese city takes a phone payment before sunrise, the everyday transaction layer Tencent built and now has to fund with AI compute.",
   "alt": "Photo-realistic image of a market vendor accepting a QR code payment from a customer's phone in an early-morning Chinese street market."
 }
}

assert chr(92) + chr(34) not in body, "escaped quote leaked into bodyHtml"
json.dump(doc, io.open(PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("WROTE", PATH)
print("words:", len(" ".join(p for p in paras if p != "@@CARD@@").split()))
print("stats-card:", "stats-card" in body, "| disclosure:", 'class="disclosure"' in body)
