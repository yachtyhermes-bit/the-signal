# ETF Review — VOO (Vanguard S&P 500 ETF) — edition 8

- **Published:** 2026-11-04 · `https://readthesignal.net/article/etf-review-voo-2026-11-04/`
- **Slug:** `etf-review-voo-2026-11-04` · sector `etfs` · ticker `VOO`
- **Words:** 2,371 (spec 1,800–2,500) · prose-lint exit 0, 0 FAIL, 32 WARN
- **Writer:** google/gemini-3.8-flash one-shot, 9,046 in / 5,182 out, **$0.0262**
- **Hero:** FAL flux/schnell, 1 generation of 2 allowed · 1920×1080 · 443,244 B · md5 `28d40e9e…`
- **Commit:** `6b3212a5` (JSON + hero pair only; fast-forward push, no worktree needed)
- **Next in rotation:** AIPO

## The angle

VOO is sold as the diversification default. The piece argues it is now a ten-stock,
single-sector fund, and that the two stories told to explain why Vanguard is special are both
dead. That second half is what made the edition worth running — it is genuinely buried and
almost no VOO holder knows it.

1. **"Vanguard is at cost."** Vanguard's own ownership page footnote reads "Vanguard does not
   operate at cost." At-cost / no-profit language left its SEC filings around 2019.
2. **"Only Vanguard can run the dual-share-class structure."** Exemptive relief 2000, patent
   2003, **patent expired May 2023**. DFA got the first non-Vanguard relief 2025-11-17; ~100
   funds had applied by 2026-03-17, ~30 approved; F/m launched Feb 2026, Dimensional Mar 2026,
   Fidelity filed.

## Verified numbers (all fetched live on 2026-11-04)

| Metric | Value | As of | Source |
|---|---|---|---|
| VOO share class | $1.032T (whole pool $1.732T) | 9/30/26 | Vanguard fact sheet F0968 |
| First ETF to $1T | 2026-06-02 (IVV $861B, SPY $786B same day) | — | Morningstar |
| Expense ratio | 0.03% (mgmt 0.02 + other 0.01) | 4/28/26 | Prospectus p968 |
| 10-yr fee cost on $10k | $39 ($3/$10/$17/$39) | — | Prospectus example |
| Top 10 weight | 40.6% | 9/30/26 | Vanguard fact sheet |
| IT sector | 39.7% | 9/30/26 | Vanguard fact sheet |
| Holdings | 505 fund vs 503 index | 9/30/26 | Vanguard fact sheet |
| Turnover | 2.4% | FY2025 | Vanguard fact sheet |
| Bid/ask spread | 0.004% (30-day median) | 10/28/26 | Vanguard advisors page |
| 10-yr return | 15.29% vs index 15.33% | 9/30/26 | Vanguard fact sheet |
| YTD total return | ~11.6% (11.55% mine / 11.58% Vanguard) | 11/03/26 | yfinance + Vanguard |
| Forward P/E | 18.7x vs 5y avg 19.8x, 10y avg 19.1x | 10/30/26 | FactSet |
| Trailing P/E | 24.7x | 9/30/26 | Vanguard fact sheet |
| Consensus EPS growth | CY26 +32.9%, CY27 +16.3% | 10/30/26 | FactSet |
| Mag 7 vs 493 Q3 EPS | +22.6% vs +32.6% | 10/30/26 | FactSet |
| Dividend yield | 1.06% trailing / 1.02% SEC | — | yfinance / Vanguard |
| Securities lending net to fund | $10.0M on $839.1B (~0.12 bp) | FY2025 | SAI sai040 |

Top 10 (9/30/26): NVDA 8.4 · AAPL 7.4 · MSFT 5.8 · GOOGL(A+C) 5.5 · AMZN 3.7 · AVGO 2.5 ·
META 2.4 · MU 1.8 · TSLA 1.5 · AMD 1.5. Semis = 14.2% in four names.

`tickers[]` = NVDA, MSFT, GOOGL, MU. **AAPL is VOO's #2 holding but has no stock page** in
`data/financials.json` — 9 of 10 top names are pill-able.

## Corrections applied to the writer draft

1. **"thirty basis points of spread"** → "four-tenths of a basis point of spread". 0.004% is
   0.4 bp, not 30. Real error, caught in read-through.
2. **"less diversified than it has been in half a century"** → "than the index has been in three
   decades". The "half a century" superlative had no source; the 1990–2015 18–23% range does
   support three decades.
3. **"active managers still ask for seventy-five basis points"** → "many multiples of that".
   75 bps was an unsourced specific.
4. **"It is as liquid as cash"** → dropped (overstated).
5. **"in 2026 alone"** (flows) → "so far in 2026" — $69B is YTD, not full-year.
6. Trimmed 3,159 → 2,371 words. Paragraph-sentence FAILs (4 paragraphs > 6 sentences) split;
   sentence-length SD restored 5.9 → 6.0 to clear the flat-rhythm gate.

## What could NOT be verified

- **S&P 500 methodology PDF** — spglobal.com returns 403. Eligibility screens and committee
  discretion are sourced from the 6/4/2026 consultation release plus VOO's prospectus instead.
- **"Top 10 as % of S&P 500"** has three defensible answers by method: 40.6% (Vanguard,
  fund-level, 9/30/26 — used), 37.3% (S&P factsheet, index-level, 10/30/26, counts GOOGL/GOOG
  separately), 40.7% (RBC/FactSet, 12/31/25). Article states the fund-level figure and its date.
- **Top-10 return contribution (68%)** is our own estimate — 9/30 weights × YTD price return,
  price-only, no rebalancing. Article labels it "by our rough arithmetic".
- **Premium/discount history** — one snapshot (11/03/26, −$0.01), not a distribution.
- **IVV 0.03%** confirmed only via Yahoo `netExpenseRatio`; ishares.com is 403.
- **$69B YTD inflows** from InvestmentNews citing Bloomberg; underlying flow data not seen.
- **No VOO-specific structural news Aug–Nov 2026 exists.** The window's news is index-level
  (9/21 rebalance), SEC-level (7/27 no-action relief), and competitor-level. The article does not
  claim Vanguard changed VOO's fee or structure in that window — it didn't.

## Notes for the next run

- Research agent reported `web_extract` is **dead** in this profile: no provider registered for
  'serper'. It used curl + pypdf throughout and it worked fine — Vanguard PDFs (`fund-docs.vanguard.com`)
  are plain curl-200.
- Yahoo's `ytdReturn` field for VOO/IVV/SPY is a **stale 9/30/2026** figure (12.72%). Do not use it
  as YTD; compute from adjusted closes through the publish date.
- The hero-generation script written by the visualist (`scripts/gen-etf-review-voo-hero-20261104.py`)
  was deliberately left untracked. It is reusable as a hero template.
