# ETF Review — SPMO (2026-11-25) — production notes

Live: https://readthesignal.net/article/etf-review-spmo-2026-11-25/
Slug: `etf-review-spmo-2026-11-25` · ticker SPMO · sector `etfs` · date 2026-11-25T18:00:00Z
Title: The ETF Review: SPMO Is Trapped in a Chip Trade Until March
2,500 words · writer google/gemini-3.8-flash, 7,266 in / 5,093 out, $0.0245 · prose-lint PASS (WARNs only)

## Why SPMO (rotation logic)
Pass one of the rotation list (SPMO, QQQM, SHLD, SEIM, SEIV, PAVE, MTUM, VOO, AIPO, SMH) is complete —
all ten have an edition. This edition therefore starts pass two at the top of the list, with a fresh
thesis rather than a re-run: the fund was covered on 9/23/2026 on the September reconstitution itself;
nine weeks later the consequence of those rules is the story.

## The thesis
A rules-based fund cannot react. The September reconstitution rebuilt the book on momentum measured
through the end of July (formula P(M-2)/P(M-14)), rotated out of the AI architects (Nvidia ~9%,
Broadcom >6%) and into commodity chipmakers (Micron 7%, ~11% memory/storage, ~a fifth semis), then
held through a ~36% drawdown in the semiconductor index from its Oct 6 high. SPMO is −26.8% from its
June peak, +2.5% YTD versus +6.2% for the S&P (through 11/24), and cannot change a single position
until the third Friday of March 2027.

The buried detail that carries the piece: the 9% single-issuer cap binds only at the rebalance. Apple
back-solves to ~9.19% at the Sept 18 reset and has drifted to 11.91% by doing nothing — the cap is a
one-day-a-semester rule, not a risk controller.

## Numbers used (all verified, as of 11/24/2026 unless noted)
- ER 0.13%; AUM ≈$18.5B (from ≈$21.6B on 7/1 — price, not flows; shares 156.72M, flat/slightly up);
  inception 10/9/2015; 105 holdings; index = S&P 500 Momentum.
- Top 10 = 50.2% (AAPL 11.91, MU 7.00, JNJ 5.87, GOOGL 4.86, AMD 4.74, GOOG 3.91, XOM 3.68,
  INTC 3.15, MRK 2.60, CSCO 2.50). Top 25 = 72.8%. Tech 46.2%. Alphabet two classes ≈8.8%.
- Returns: SPMO YTD +2.46 / 1y +4.80 / 3y +26.03 / 5y +14.52 / 10y +17.78 / SI +16.52 p.a.
  SPY +6.23 / +8.65 / +17.85 / +10.36. MTUM −0.70 / +2.86 / +18.76 / +6.78 / +13.79.
  JMOM +8.95 / +11.29 / +20.34 / +9.84. VFMO +5.08 / +8.70 / +19.55 / +8.72.
- Valuation: SPMO 19.05 trailing / 13.12 forward / 0.91% yield vs SPY 22.02 / 17.61 / 1.06%.
  The 19→13 gap implies ~45% expected earnings growth (memory/HBM doing the work).
- Tape: −26.8% Jun 22 → Nov 20; July −10.96% vs S&P −0.13%; Nov 5 −7.26% (SOX −12.25%, MU −17.5%,
  AAPL −1.5%); Nov 20 −4.80% vs −3.70%; Nov 23 +5.69% snapback; 9/18→11/25 −21.8% vs SPY −7.3%.
- Trading: premium/discount +0.02% (11/24), median 0.01%, widest 0.11%; 1.81M shares/day ≈$220M.

## Deliberately NOT published (unverifiable this run)
Bid/ask spread, tracking difference vs the S&P 500 Momentum TR series, securities-lending income, and
the March 2026 add/drop list. Invesco's fund page and fact-sheet PDF return 406 to non-browser clients,
so issuer-native AUM/returns could not be pulled; aggregator figures carry explicit as-of dates.

## Corrections applied to the writer draft (factual precision, not style)
1. Subtitle said the screen "bought memory at the autumn peak" — the rebalance actually CUT semis
   (40.8% → 27.8% of the index) and trimmed Micron from 10.94% to 8.95%. Reworded: it rotated into
   commodity chipmakers *weeks before* that complex topped (peak = Oct 6, reset = Sept 18).
2. Body "at the exact moment memory stocks hit their peak" → "about three weeks before".
3. "legally obligated to hold" → "bound by the index rules" (no legal duty; it is a mandate).
4. "annualized volatility" → "volatility of its daily returns" (S&P's actual definition).
5. Turnover "44% of its holdings" → "Turnover is reported at roughly 44% of the portfolio a year"
   (secondary source, not issuer-confirmed).
6. Title: writer's "SPMO Locked In A Crashing Semiconductor Trade Until March" was missing its verb and
   read tabloid — replaced with "SPMO Is Trapped in a Chip Trade Until March" (12 words, one sentence).

## Lint history
First pass FAIL: flat rhythm SD 5.8. Splitting two 29/34-word sentences made it worse (5.6) because it
removed the long tail; the fix was widening both ends — four content-bearing longer sentences plus three
short beats ("Nine weeks.", "The cap is not a safety net."). Final SD 6.02, mean 14.4, readability 54,
em-dashes 1. Then trimmed to land exactly on the 2,500-word cap.

## Build / deploy
`npm run build` → 1,443 files, 708 sitemap URLs. Deploy from `dist/`: `rm -rf .vercel`, `vercel link
--project the-signal --yes`, `vercel --prod --yes --archive=tgz` → dpl_HUgGEw7wPkoSNdJ4D5a1z3u3fUqi,
aliased. Live verified: article 200, datePublished 2026-11-25T18:00:00Z, hero R2 200 (ETag == md5
b5afe8552e18396ea4a3f2c58026b3b1), homepage featured card + /sector/etfs card present, zero exact
share prices in body, all 15 source links 200/202/403 (paywalls pass).

## Links audit
15 links, no 404s. 403s = S&P methodology PDF, both Seeking Alpha notes, AP (bot-block/paywall class).
