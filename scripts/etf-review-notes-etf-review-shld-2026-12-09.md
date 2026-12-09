# ETF Review — SHLD (Global X Defense Tech ETF), 2026-12-09

Live: https://readthesignal.net/article/etf-review-shld-2026-12-09/
Sector: https://readthesignal.net/sector/etfs/
Rotation: cycle 2, position 3 (SPMO 11/25 → QQQM 12/2 → SHLD 12/9). Next: SEIM.

## Writer
- Model: google/gemini-3.8-flash, one-shot via scripts/gemini-writer.py
- 7,659 in / 8,569 out = **$0.0379**; 2,334 draft words → 2,276 published words
- prose-lint: no FAILs (WARNs only: long paragraphs, rhythm SD 6.0, word count vs 500-900 daily target)

## Angle
SHLD's previous edition (9/30) covered "the defense fund that never bought Boeing" and flagged that
the five biggest positions would be cut at the Dec 1 reset. This edition answers what the reset
actually did. **Lead correction from research:** the index is **semi-annual** (selection day first
Friday of May and November; effective from the open after the last index business day of the month),
not an annual Dec 1 event. Article says "November reset, effective Dec 1" and explicitly calls it
semi-annual.

## Key verified facts used
- Fund: 50 holdings, $5.11B AUM (12/9), TER **0.50%**, non-diversified, passive, full physical
  replication, 30-day median bid-ask 0.05%, semi-annual distributions, SEC yield 0.55%.
- Caps (methods §2.5): 8% single security; constituents >5% keep weight until the group aggregate
  hits 40%; after that anything >5% is capped at 4.50%; then all remaining capped at 4.5%.
- Reset (Nov 27 → Nov 30 holdings files, the 11/30 file carries post-trade share counts):
  top five 48.19% → 39.28% (−8.91pp), ≈**$454.7M** sold in one day; gross trading ≈$1.0B (~20% of
  the fund). PLTR 10.87→7.96, LMT 9.83→8.00, RTX 9.67→7.70, GD 9.13→7.86, NOC 8.69→7.76.
  Mirror side: Rheinmetall **2.93% → 4.52%**, shares +57%, ≈**$78.1M bought at an average of
  $842.39**. Zero constituent changes at this reset (name changes happen in May: BAH/NPK/AADX added,
  RCAT/ELS AU/ARYT IT removed).
- Cap is decorative between resets: PLTR 10.40% (9/9) → 11.79% (9/30) → 7.96% post-reset → 8.47%
  (12/2) → 8.33% (12/8).
- Post-reset: top five 39.11%, top ten 60.87%; 28 names under 1% = 10.60% combined.
  Country: US 63.34%, non-US ≈36.7% (8/31/26 fact sheet).
- Returns (computed, adjusted closes + dividends, 12/9 close): SHLD YTD −1.10%, 1Y +0.23%,
  3Y ann +33.76%, since inception ann +34.50% (cum +160.97%); 2024 +35.03%, 2025 +74.16%,
  2026 −1.07%. ITA +2.89% / +9.02% / +22.54%; XAR −3.29% / +0.98% / +21.74%; SPY +6.81%. SPY since
  9/14/23 ann 17.46% → SHLD ≈1.98x (article says "nearly double", NOT "more than doubling").
- Valuation: trailing P/E 28.54 (ITA 29.53, XAR 30.04, S&P 21.93); forward 22.50 vs ITA 28.59;
  yield 0.66–0.70% vs ITA 0.26%. i.e. SHLD is CHEAPER than its nearest rival — the premium is vs the
  S&P. Forward compression implies ~27% earnings growth.
- Fees: 0.50 vs ITA 0.37 = 13bp = **35% more expensive**; ≈$129 extra drag on $10k over ten years.
  Tracking difference −0.55 to −0.76pp/yr (6/30 and 8/31 official index-vs-NAV figures).
- Bear case evidence: Nov 30 sale forfeited ≈**$23.1M (0.49% of NAV)** as the sold names rose
  2.0–8.5% over seven sessions; Rheinmetall then fell another 6.3% (≈$5.1M paper loss on the add).
  Politics: Nov 3 2026 Democrats won both chambers; LMT −6.88% next session (worst since Jul 2025),
  LHX/NOC ~−5–6%, ITA only −2%; Jefferies models $1.15T vs Trump's $1.5T request. Outflows (Bloomberg
  12/8): ITA −$922M record quarter, XAR −$511M, PPA −$263M. SHLD AUM $6.83B → $5.11B and shares
  110.46M → ~80M while NAV rose 3.3% ⇒ **derived** $1.7–1.9B net redemptions (~a quarter of the
  fund) — labelled as our derivation, not reported.

## Edits made to the writer draft (hard rules only, prose otherwise verbatim)
1. Tracking-difference sentence: added "As of the end of August" (as-of period required).
2. "more than doubling the broader market" → "nearly double the broader market's pace" (1.98x).
3. "capped at a three to five percent allocation" → "sized as a satellite rather than a core
   position" (no directive allocation advice).
4. "you should stay far away from SHLD" → "SHLD is the wrong tool" (analysis, not advice).
5. Split a 35-word NAV sentence + a 9-sentence paragraph (prose-lint FAILs).

## Housekeeping
- `public/img/` was wiped mid-run by another process (217 tracked deletions). Restored with
  `git checkout -- public/img`; the 216 tracked heroes are back and the new hero is on top.
- Hero: 1536×864, 369KB, R2 200, md5 1558a1f3643a0c085b0debc74bb96b3d == local. Visualist used 2 FAL
  generations (cap respected) and repainted the ground in `scripts/retouch-shld-hero-20261209.py`
  after render 2 came back on cream rather than a dark ground.

## Next edition
SEIM (First Trust / SEIM is next in list order after SHLD). Watch: SEIM has not been covered since
10/07, so the second cycle returns to it.
