# Focus List 2026-12-05 — review notes

Not for delivery. Things a human should know about this edition.

## Selection
- Intended set was AVGO, CEG, SOFI + one non-AI name. **Both AVGO and SOFI had article JSONs
  modified inside the 5-day exclusion window** (`avgo-openai-stall-broadcom-115b-test`, 4 Dec;
  `sofi-deposit-moat-bank-charter`, 4 Dec), and CEG/VST/AMAT/AMZN/AVAV/NFLX/RTX/GOOGL/AXON had all
  appeared in the 14 or 28 November editions. Substituted MU, ANET, META, RTX — none appeared in the
  last three Focus Lists and none has a post modified since 30 Nov. Sectors: ai (MU, ANET), mega-cap
  (META), defense (RTX) = three sectors, META and RTX are beginner-recognisable.
- ZS was researched and dropped: CrowdStrike agreed on 22–23 Nov to acquire Zscaler all-stock at a
  fixed 1.135 CRWD ratio. It is a merger-arb instrument now, not a growth stock, so it fails the
  "name we like at these prices" test. Do not put ZS in a Focus List until the deal closes or breaks.

## Correction carried in this edition
- The 28 November edition quoted the PJM 2029/30 capacity auction price cap as $325/MW-day. That is
  the **2028/29** cap. PJM's own planning-parameters document (3 Sep 2026, Docket ER26-1556) sets the
  2029/30 collar at **$337.83 cap / $181.91 floor**. The new edition states the correct figure in the
  scorecard; the 28 Nov article itself was not regenerated (user rule: never rewrite published
  pieces). Worth fixing if that page is ever edited for another reason.

## Facts worth re-checking before anyone quotes them
- MU forward EPS of $203.89 (yfinance `forwardEps`) implies a 3.6x forward multiple that looks too
  good; annualising the company's own FQ1 guide gives ~4.8x. The article deliberately says "roughly
  five times the annualised rate implied by current guidance" rather than quoting the 3.6x.
- MU: $12.747B "issuance of debt" in the FQ4 cash-flow statement is customer contract deposits, not
  borrowing. Total debt is $5.2B. Do not repeat the yfinance reading.
- META Q3 ex-charge EPS (~$7.40) is secondary-source only; the article quotes operating margin
  ex-charge (~35%), which reconciles from the release, not the EPS.
- ANET Q4 2026 earnings date is **not** company-announced; the article says "early February".
- RTX Q4 date is an estimate (26 Jan 2027); the article says "late January" and flags that the
  company has not confirmed it.
- AVAV reports fiscal Q2 FY27 on Tuesday 8 December after the close — confirmed in AV's own 24 Nov
  release. The next edition must grade that print.

## Build/deploy
- Build: 1,521 files, 694 articles, sitemap 747 URLs.
- Deploy: `npx vercel --prod --yes --archive=tgz` from `dist` with `dist/.vercel/project.json`
  copied from the repo root (avoids the new-project trap). Deployment READY; readthesignal.net
  serves the new page (200, title verified), homepage card present, R2 hero 200.
- Hero: 1536x864, 366,817 bytes, md5 c0f3aea37c8a18ae62797a13c61b06e2, 2 FAL generations total.
