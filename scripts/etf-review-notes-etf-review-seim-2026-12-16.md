# ETF Review — SEIM — 2026-12-16

**Slug:** etf-review-seim-2026-12-16
**Fund:** SEI QiM U.S. Large Cap Momentum Active ETF (Cboe BZX: SEIM)
**Writer:** google/gemini-3.8-flash one-shot via scripts/gemini-writer.py — 2,720 words total, 7,028 in / 6,006 out, $0.0278
**Body:** 2,685 words, 7 `<h2>` sections, prose-lint PASS (WARNs only; rhythm SD 6.0, avg sentence 14.5, reading ease 54)

## Rotation decision
All ten funds in the list (SPMO, QQQM, SHLD, SEIM, SEIV, PAVE, MTUM, VOO, AIPO, SMH) already had an
edition, so the rotation has entered a second pass in list order. The prior three editions are
11/25 SPMO, 12/02 QQQM, 12/09 SHLD — so this week is SEIM, next is SEIV (last covered 10/14).
No daily edition in the last three days touched SEIM.

## Angle (deliberately different from the 10/07 edition)
The 10/07 piece argued SEIM "silently clones the S&P" and lags pure momentum rivals. This edition
uses the two holdings snapshots to show what the optimizer's *secondary* value/quality/low-volatility
exposure actually did in 2026: the fund rotated from Nvidia 6.6% / Alphabet 6.0% (Sept 30) to Microsoft
4.91% as its largest position (Dec 11), added Amgen, Altria, Target, Cardinal Health and Bank of New
York Mellon, cut its largest position from 7.0% in June to 4.91% now — and then beat both index rivals
through the November unwind (SEIM −15.2% since Oct 7 vs SPMO −20.0%, MTUM −20.6%) while still trailing
them and the S&P 500 for the year (SEIM +1.4% YTD vs VOO +2.4%, SPMO +3.2%, MTUM +2.7%).

## Data verified before writing
- Prospectus (497K, 7/31/26, SEC): 0.15% unitary fee (mgmt 0.15%, 12b-1 none, other 0.00%), strategy
  language, "secondary exposures to other factors, including value, quality and low volatility".
- N-CSRS 9/30/26: net assets $1,530,624K, 78 holdings, advisory fees $1,069K, turnover 36% for the
  six-month period, sector weights (IT 43.3%, CD 13.4%, Ind 12.5%, Fin 12.3%, Comm 7.1%, HC 6.6%,
  Staples 3.2%, Util 1.3%), top ten (Nvidia 6.6, Alphabet Cl A 6.0, Apple 3.5, Visa 3.1, Lam 3.1,
  Dell 3.0, Microsoft 2.9, Micron 2.9, J&J 2.7, BNY 2.6).
- Rename supplement 497 (filed 6/01/26): "SEI Enhanced U.S. Large Cap Momentum Factor ETF" →
  "SEI QiM U.S. Large Cap Momentum Active ETF" effective June 8, 2026; QiM = Quantitative Investment
  Management, a team within SEI's Investment Management Unit.
- Current holdings (Dec 11, via stockanalysis/Finnhub feed): MSFT 4.91, V 4.19, NVDA 4.13, AAPL 4.10,
  MU 3.20, JNJ 2.98, GOOGL 2.84, BNY 2.79, FTNT 2.70, CAH 2.64; top ten 34.50%; 77 holdings; AUM ~$1.43B.
- Returns recomputed from daily closes (auto_adjust=True, total return): YTD, 3-yr annualised, since
  10/7, peak-to-date and the Nov 5 session for SEIM/SPMO/MTUM/VOO — all matched the analyst digest to
  within 0.1pp. SPGlobal methodology page confirmed SPMO's index weighting (float-adjusted cap × momentum
  score, cap of lower of 9% or 3× parent weight) and semi-annual March/September rebalance.
- Deliberately NOT used: the analyst's "81% FY turnover" (the issuer report says 36% for the half-year),
  any 1-year return figure (stockanalysis 1.05% vs computed 3.16% — basis conflict), any bid/ask spread,
  any rebalance schedule for SEIM (not disclosed).

## Fixes applied to the writer's draft (facts only, prose untouched)
1. "Then came October 7. On that session, the momentum trade abruptly broke." — FALSE: Oct 7 was SEIM
   −0.78%, SPMO +0.01%; the funds peaked June 22/30 and the slide ran through mid-October. Replaced with
   a mid-October slide → Nov 5 rout framing.
2. "from the October 7 peak" — Oct 7 was not a peak; dropped "peak".
3. "it has not passed on taxable distributions to investors" — the fund distributes quarterly and SEI's
   own disclosure warns of short-term gains from active trading. Replaced with the verified disclosure
   language + the 36% turnover point.
4. "without waking up to single-day 8% losses" — SEIM's worst day was −5.7%; the 8.2% belonged to MTUM.
   Re-anchored to MTUM's November session.
5. "buy pharmacies" → "drug distributors"; "regional custodians" → "custody banks" (Cardinal Health is a
   distributor; BNY is not regional).
6. Subtitle reworked from "turning high-beta tech into drugstore staples" for accuracy.

## Hero
One generation kept (attempt 2 failed QA on baked-in faux text), ink+watercolour desk still life with a
brass-and-wood mechanical apparatus, stacked blank paper and a leather case. 1920×1080, 379,201 bytes,
R2 200, ETag == local md5. Caption/alt describe only what is in frame. No people, no text, no signature.

## Not claimed
No causality on trade timing (only two holdings snapshots exist and trade dates are not disclosed), no
price targets or quotes from named people, no news-outlet links for the November momentum selloff (no
URLs available — the move is evidenced by the verified return figures instead).
