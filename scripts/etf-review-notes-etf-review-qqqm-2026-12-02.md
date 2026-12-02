# ETF Review — QQQM (2026-12-02) — production notes

Live: https://readthesignal.net/article/etf-review-qqqm-2026-12-02/
Slug: `etf-review-qqqm-2026-12-02` · ticker QQQM · sector `etfs` · date 2026-12-02T18:00:00Z
Title: The ETF Review: QQQM Rebuilds Once a Year, and the Caps Never Bind
2,443 words · writer google/gemini-3.8-flash, 6,556 in / 6,859 out, $0.0306 · prose-lint PASS (WARNs only, SD 6.1)

## Why QQQM (rotation logic)
Pass one of the rotation list (SPMO, QQQM, SHLD, SEIM, SEIV, PAVE, MTUM, VOO, AIPO, SMH) completed on
11/18 with SMH. Pass two opened on 11/25 with SPMO. Next in list order = QQQM, last covered 9/16/2026.
Fresh thesis, not a re-run: the September piece was concentration + cheaper clones; this one is the
calendar — the once-a-year rebuild — and what the May 2026 rulebook does when it fires.

## The thesis
The Nasdaq-100 rebuilds its whole book once a year, and this year that auction lands on Friday 18
December, with the index ~12% below its 6 October record after a 19.8% slide to the 20 November low.
Because the caps are inert (biggest position 9.03% against a 24% ceiling; the >4.5% cohort ~26%
against a 48% trigger), the annual reset is the only moment the rules actually do something. Fast
Entry, added in May 2026, imports new listings without removing anyone: SpaceX entered 15 days after
its IPO, at ~1.3%, now 2.73%. The fee argument is over (QQQM 0.15% vs QQQ 0.18%, $3/yr on $10k) and
two clones now undercut it on price but not on spread.

Buried detail that carries the piece: the issuer's "top ten = 45.85%" splits Alphabet across two share
classes — combine GOOGL 2.78% + GOOG 2.60% and Alphabet is the 4th-largest company at 5.38%, making
the true top-ten company weight 48.45%.

## Numbers used (verified this run)
- Fund: QQQM, ER 0.15%, AUM ~$106B (yfinance totalAssets $106.0B; crossed $100B July 2026),
  inception 13 Oct 2020, 106 holdings, quarterly distributions ($0.31266 paid 9/25/26), yield 0.46%.
- Total return to 12/2/26 (computed from adjusted closes): QQQM +9.20 YTD / +7.98 1y / +20.42 3y p.a. /
  +12.12 5y p.a. / +15.01 p.a. since inception (+135.9% cum). QQQ +9.16 / +7.94 / +20.35 / +12.05.
  VOO +9.51 / +9.91 / +18.80 / +11.67. ^NDX price index +8.74 / +7.44.
- Tape: NDX record close 31,224.47 (10/6/26) → 25,028.98 (11/20/26) = −19.84%; now −12.07% from peak.
  QQQM 312.76 → 251.23 → 275.21. 2022: QQQM −32.52% vs SPY −18.18%.
- Holdings 11/27/26: AAPL 9.03, MSFT 6.32, NVDA 6.26, AMZN 4.73, TSLA 3.63, MU 3.48, AMD 3.30,
  META 3.23, WMT 3.09, GOOGL 2.78 = 45.85 published; SPCX 2.73, GOOG 2.60, AVGO 2.56, COST 2.32,
  PLTR 1.89, CSCO 1.82, INTC 1.44, PANW 1.42. Alphabet combined 5.38% → real top-10 company 48.45%.
- Movers YTD: MU +157.1, PANW +117.3, AMD +115.9, INTC +65.6, AAPL +29.7; NFLX −35.5, NVDA −18.0,
  TSLA −5.5, META −1.9, MSFT −1.1, AVGO −0.4. Three months: MU −23.3, INTC −32.1, NVDA −31.9,
  LRCX −29.8, AMAT −23.2.
- Rules (May 2026 rewrite): price × lesser of shares or 3× free float (10% min-float rule gone);
  24%→20% single cap, 48%→40% cohort cap, December-only 15%→14% and top-five 40%→38.5%; Fast Entry
  top-40 rank, score day 7, announce day 10, add day 15, no incumbent removed.
- December reconstitution: ranks at 11/30 close; announcement after the close Fri 11 Dec; trade the
  closing auction Fri 18 Dec; effective open Mon 21 Dec. NOTHING announced as of 12/2 — the piece says
  any circulating list is speculation and names no incoming or outgoing tickers.
- Costs: QQQM spread 0.01% median (~3c), QQQ 0.003%, premium/discount +0.01% (275.85 vs NAV 275.82);
  volume ~$1.15B/day vs QQQ ~$30.8B/day. QQQ conversion Dec-2025 cut fee 0.20→0.18%, enabled lending,
  ~$130M incremental H1'26 revenue, $14B Q2 inflows. Clones: QNDX 0.10% (6/24/26), IQQ 0.12%/0.10% net
  through 7/31/27, spreads ~0.04%.
- Valuation (NDX, 9/30/26, Siblis): trailing 35.1x, forward 23.3x, CAPE 58.9 (98th pct since 2002),
  1y earnings growth +48.9%; March-2000 peak trailing ~90x.

## Deliberately NOT published (unverifiable this run)
Issuer-native AUM/returns/NAV series (invesco.com fund pages + fact sheets 406 to non-browser clients),
tracking difference as an issuer figure, securities-lending revenue split, December add/drop names.
The piece attributes AUM/holdings to stockanalysis (11/27 and 12/1 dates) and returns to computed
adjusted closes, so every figure carries a stated as-of.

## Corrections applied to the writer draft (factual precision, not style)
1. "a brutal 19.8% plunge in November" → the 19.8% is peak-to-trough (6 Oct → 20 Nov), not a
   November-only move.
2. "Micron dropped 23% from its recent peak" → −23% is a three-month change.
3. "SpaceX sits right behind the leaders at 2.73%" → it is 11th, just outside the top ten.
4. "why the fund currently holds 106 names" → Fast Entry is "one reason", not the only one.
5. 2022 figure 32.6% (that is QQQ) → 32.5% for QQQM (computed −32.52).
6. Duplicate spread sentence introduced during the paragraph split removed.
7. Title: writer's "Inside QQQM Before the December Reconstitution" fails the 2-week test and carries
   a verdict-free hook — replaced with the durable thesis.
8. Subtitle/summary rewritten to lead with the verified numbers (same 2-week rule).
9. "<h2>Close</h2>" → "<h2>The Bottom Line</h2>" (no meta headings).

## Lint history
First pass FAIL: five paragraphs over 6 sentences + flat rhythm SD 5.7. Splitting the paragraphs and
widening both ends (two ~31-word explanatory sentences, three short beats) took SD to 6.1, mean 14.0,
reading ease 53, em-dashes 1, slop 0.4/1k. Exit 0.

## Build / deploy
`node build.js` → 1,791 internal links canonicalised, 733 sitemap URLs. Deploy from `dist/`:
`rm -rf .vercel`, `vercel link --project the-signal --yes` (projectId prj_injzyv7DMJ348G6KnMlHkz19i2U7
confirmed == root), `vercel --prod --yes --archive=tgz` → ready.
Live verified: article 200, `datePublished` 2026-12-02T18:00:00Z, hero R2 200 (335,711 bytes, matches
local file), og:image points at the R2 URL, /sector/etfs lists the piece, homepage carries the title,
no exact share prices in the body.

## Links audit
16 links: 200 ×9, 403 ×5 (Bloomberg, ETF Database, Kalkine, BigGo, MEXC — paywall/bot-block class, PASS),
406 ×1 (Invesco APAC methodology page — issuer bot-block, PASS), plus the Invesco QQQ product page 200.
