# Research brief: Customer concentration in AI infrastructure

**PROPOSED SLUG:** `customer-concentration-ai-infra-explainer-2026`

**Working title angle:** "How to Read a Customer-Concentration Footnote" — mechanics first, then three worked examples (CoreWeave, Broadcom, Constellation). Evergreen: no date-stamped claims in prose; all dates live in the links.

**Why this is NEW vs. the four existing explainers** (take-or-pay, hyperscaler capex math, GPU depreciation, Nscale sale): none of them covers the *disclosure mechanics*. Take-or-pay explains the contract clause and RPO/prepayments; this piece explains the two separate rules that force (or allow) a company to publish "Customer A = 67%," what the lettered table hides, why the 10% line is a cliff, and why revenue concentration and backlog concentration can point in opposite directions. Do NOT re-explain take-or-pay, RPO/prepayment economics, depreciation lives, or the Nscale campus. Reference take-or-pay in one clause at most (it is the counterargument, not the subject).

---

## THE MECHANIC

- **Two different rules, two different thresholds, two different documents.** The financial-statement footnote is ASC 280-10-50-42: if revenues from a single external customer are **10% or more** of an entity's revenues, a public entity "shall disclose that fact, the total amount of revenues from each such customer, and the identity of the segment or segments reporting the revenues." The *same paragraph* adds: "The public entity need not disclose the identity of a major customer." It applies to every public entity, including one-segment companies, and — per PwC and EY — the entity-wide disclosures are **annual only** (10-K/20-F, not 10-Qs). The other rule is Reg S-K Item 101(c)(1)(i), the business description: describe "any dependence on revenue-generating activities, key products, services, product families or customers." That one is principles-based; the SEC's 2020 amendments (Release 33-10825) **deleted** the old Item 101(c)(1)(vii) requirement to *name* any customer at 10% of consolidated revenue whose loss would be material. Practical result: the 10% number is close to mandatory; the name is voluntary.
- **So companies use letters, and the letters are not a tracked panel.** CoreWeave's FY2025 10-K prints "Customer A 67% / 62% / 35%" for 2025/2024/2023 with the footnote "The customer references of A through D may represent different customers than those reported in a previous period." Broadcom prints "one customer" without a letter at all. Only because CoreWeave chose to add the sentence "our top customer, Microsoft" in Item 1A do you learn who Customer A is — and in its Q3 2026 10-Q that sentence is gone; Microsoft now appears only in a competitor list and in "Other significant customers include Microsoft and OpenAI."
- **The 10% line is a cliff, in both directions.** Below 10% a customer is invisible: five customers at 9% each are 45% of revenue with zero disclosure. Above it, only the percentage and the segment are owed — not the dollars per segment, not the contract term, not the concentration of accounts receivable (though companies often volunteer AR percentages: Broadcom 68%, CoreWeave 68%, Nebius 83% at various year-ends). Because the rule aggregates entities under common control — and treats a government as one customer — the disclosed number can be larger than any single negotiating relationship.
- **"Customer" means whoever owes you the money, not whoever uses the product.** Broadcom's 10% customer is a distributor: the FY2023 10-K named WT Microelectronics at 21% of net revenue; since the FY2024 10-K the company says only "one customer, which is a distributor," at 28% (FY2024), 32% (FY2025) and **49%** (FY2026). Broadcom separately estimates, with "we believe," that its top five *end* customers were about 50% of FY2026 revenue. Both facts are true at once, and neither is the "real" number: the first is the legal customer, the second is management's estimate of end demand. A reader who only reads the table gets the wrong picture in either direction.
- **What the number does NOT tell you.** Whether the contract is multi-year take-or-pay or cancellable; whether the customer is investment grade and prepaying; whether the customer is also a competitor building its own capacity; whether absolute dollars from that customer are rising even as the percentage falls (arithmetic on the filed numbers: top customer 72% × $982M = ~$707M in Q1 2025 vs. 45% × $2,078M = ~$935M in Q1 2026 — if the letter refers to the same company); and whether the nominal customer is a pass-through. The percentage is a starting point for four questions, not a verdict.

---

## VERIFIED NUMBERS

| Figure | Disclosed by | Where | URL | Date |
|---|---|---|---|---|
| 10% single-customer revenue threshold; identity of customer **not** required; annual only | FASB ASC 280-10-50-42 (quoted by PwC Viewpoint) | PwC Financial statement presentation guide §25.7.7.3 | https://viewpoint.pwc.com/dt/us/en/pwc/accounting_guides/financial_statement_/financial_statement___18_US/chapter_25_segment_r_US/257_disclosures_US.html | accessed Dec 2026 |
| Reg S-K Item 101(c)(1)(i): disclose "any dependence on ... customers"; 2020 amendments deleted the named-10%-customer requirement | SEC | 17 CFR 229.101 (eCFR); Release 33-10825 (Nov 2020) | https://www.ecfr.gov/current/title-17/chapter-II/part-229/subpart-229.100/section-229.101 ; https://www.sec.gov/files/rules/final/2020/33-10825.pdf | 2020 (rule), current eCFR |
| "aggregate of approximately 67% of our revenue from our top customer, Microsoft" for FY2025; "None of our other customers represented 10% or more" | CoreWeave | FY2025 10-K, Item 1A | https://www.sec.gov/Archives/edgar/data/1769628/000176962826000104/crwv-20251231.htm | filed 2026-03-02 |
| Customer table FY2025/FY2024/FY2023: A 67%/62%/35%; B * /15%/17%; C */*/21% | CoreWeave | FY2025 10-K, Note 2 (Customer Concentration) | same | 2026-03-02 |
| "largest customer … Microsoft … 35% and 62%" of 2023 and 2024 revenue; top two = 77% of 2024 | CoreWeave | S-1 (prospectus) | https://www.sec.gov/Archives/edgar/data/1769628/000119312525044231/d899798ds1.htm | filed 2025-03-03 |
| Customer A 71% of Q2 2025 revenue (72% of Q1 2025) | CoreWeave | Q2 2025 10-Q, Note 2 | https://www.sec.gov/Archives/edgar/data/1769628/000176962825000041/crwv-20250630.htm | filed 2025-08-13 |
| Q3 2026: Customer A 24%, Customer B 30% (top two 54%); 9M 2026: A 33%, B 26% — letters only, no names | CoreWeave | Q3 2026 10-Q, Note 2 | https://www.sec.gov/Archives/edgar/data/1769628/000176962826000465/crwv-20260930.htm | filed 2026-11-12 |
| One customer 68% of net accounts receivable at YE2025 (66% at YE2024) | CoreWeave | FY2025 10-K, Note 2 | see 10-K | 2026-03-02 |
| Revenue $229M (2023), $1,915M (2024), $5,131M (2025); Q3 2026 revenue $3,661M | CoreWeave | FY2025 10-K income statement; Q3 2026 10-Q | see above | 2026-03-02 / 2026-11-12 |
| Backlog concentration with largest customer fell "from 85% to about 35% in the prior year"; customer diversification "remains a key credit risk"; issuer B+, notes B, recovery 5 (10%–30%) | S&P Global Ratings | Research Update, "CoreWeave Outlook Revised To Positive" | https://www.spglobal.com/ratings/en/regulatory/article/-/view/type/HTML/id/3543327 | 2026-04-09 |
| "During fiscal years 2025, 2024 and 2023, one customer accounted for 32%, 28% and 21% of our net revenue"; top five end customers ~40% | Broadcom | FY2025 10-K, Significant Customer Information | https://www.sec.gov/Archives/edgar/data/1730168/000173016825000121/avgo-20251102.htm | filed 2025-12-18 |
| FY2026: "direct sales to one semiconductor solutions customer, which is a distributor, accounted for 49%, 32% and 28% of our revenue" (FY26/25/24); top five end customers ~50%; one customer = 68% of net AR | Broadcom | FY2026 10-K | https://www.sec.gov/Archives/edgar/data/1730168/000173016826000094/avgo-20261101.htm | filed 2026-12-16 |
| FY2023 10-K named both: "Direct sales to WT Microelectronics Co., Ltd., a distributor, accounted for 21% and 20%" (FY23/FY22); "aggregate sales to Apple Inc., through all channels, accounted for approximately 20%" (FY23 and FY22); top five 35% | Broadcom | FY2023 10-K | https://www.sec.gov/Archives/edgar/data/1730168/000173016823000096/avgo-20231029.htm | filed 2023-12-14 |
| FY2024 10-K drops both names: "one customer accounted for 28%, 21% and 20%" (FY24/23/22) | Broadcom | FY2024 10-K | https://www.sec.gov/Archives/edgar/data/1730168/000173016824000139/avgo-20241103.htm | filed 2024-12-20 |
| Broadcom FY2026 net revenue $106,531M (FY2025 $63,887M) — 49% ≈ $52B from one distributor (derived) | Broadcom | FY2026 10-K / XBRL | see 10-K | 2026-12-16 |
| 20-year PPA with Microsoft, 835 MW, Crane Clean Energy Center (TMI Unit 1 restart), "largest-ever" PPA | Constellation Energy | press release + 8-K | https://investors.constellationenergy.com/news-releases/news-release-details/constellation-launch-crane-clean-energy-center-restoring-jobs ; https://www.sec.gov/Archives/edgar/data/1168165/000186827524000058/ceg-20240920.htm | 2024-09-20 |
| 20-year PPA with Meta for Clinton, 1,121 MW, begins June 2027; Crane restart still subject to NRC approval | Constellation Energy | press release; FY2025 10-K | https://investors.constellationenergy.com/news-releases/news-release-details/constellation-meta-sign-20-year-deal-clean-reliable-nuclear ; https://www.sec.gov/Archives/edgar/data/1168165/000186827526000032/ceg-20251231.htm | 2025-06-03; 2026-02-24 |
| No 10%-customer or "major customer" disclosure in CEG's FY2025 10-K; Microsoft named only re: the PPA and macro demand. Operating revenues $25,533M (2025) | Constellation Energy | FY2025 10-K | see 10-K | 2026-02-24 |
| DOE loan guarantee up to $1.0B for Crane restart | Constellation Energy | FY2025 10-K, Item 1 | see 10-K | 2026-02-24 |
| Microsoft contract up to $17,392.9M through Oct 2031, ~$6,958.1M upfront, 9 tranches; Meta $2,880.7M; Customer A 25% (2025) / 27% (2024), Customer B 15% (2025); one customer 83% of gross AR ($597.0M) at YE2025 | Nebius | FY2025 20-F; 6-K | https://www.sec.gov/Archives/edgar/data/1513845/000110465926052948/nbis-20251231x20f.htm ; https://www.sec.gov/Archives/edgar/data/1513845/000110465925088312/tm2525580d1_6k.htm | 2026-04-30; 2025-09-08 |
| "terms enhanced by the credit quality of the counterparty" — Nebius on debt secured against the Microsoft contract | Nebius | press release | https://nebius.com/newsroom/nebius-announces-multi-billion-dollar-agreement-with-microsoft-for-ai-infrastructure | 2025-09-08 |
| Customer concentration raises cost of equity **and** cost of debt; suppliers with government customers have lower cost of equity | Dhaliwal, Judd, Serfling, Shaikh | Journal of Accounting and Economics 61(1), 23–48 | https://doi.org/10.1016/j.jacceco.2015.03.005 | 2016 |

**Correction to the brief's premise:** "Microsoft ~71% of 2024 revenue" is not what any filing says. FY2024 was **62%** (S-1, FY2024 10-K). **71% is Q2 2025** (and 72% in Q1 2025). Kerrisdale's table and CoreWeave's filings agree on 62% for 2024. Do not print 71% as a 2024 figure.

**UNVERIFIED / do not print:** the identity of Customer A or B in any 2026 quarter (the 10-Q says the letters can change; Q2→Q3 2026 shows A 36%→24% and B 26%→30%, consistent with the two swapping, but no filing says so — call it inference or omit); Apple's share of Broadcom revenue after FY2023 (no longer disclosed); any dollar figure for the Crane or Clinton PPAs (not disclosed — Reuters: "financial details … were not revealed"); Nebius identity of the 83%-of-AR customer.

---

## ANCHOR CASE: CoreWeave (CRWV)

- **FY2022:** largest customer 16%; top three 41%. **FY2023:** Microsoft 35% (top three 73%: 35/21/17). **FY2024:** Microsoft 62%, second customer 15%, top two 77%. (S-1; FY2025 10-K comparative table.)
- **2025:** Q1 72% → Q2 71% → Q3 67% → **FY 67%**, and for the full year "none of our other customers represented 10% or more." This is the last filing that names Microsoft as the top customer.
- **2026, unnamed:** Q1 A 45% / B 20%; Q2 A 36% / B 26% / C 10% (three above the line, 72% combined); Q3 A 24% / B 30% — top two 54%. Nine months: A 33%, B 26%.
- **Dollars grow while shares fall:** revenue $229M → $1,915M → $5,131M, then $8,314M in nine months of 2026; Q3 2026 alone $3,661M. The top customer's implied dollars (share × revenue) still rose even as the percentage halved (72% × $982M ≈ $707M in Q1 2025; 45% × $2,078M ≈ $935M in Q1 2026 — arithmetic on filed figures, identity of Customer A in 2026 not disclosed).
- **New counterparties, contractually:** OpenAI up to ~$6.5B through May 2031 (Sept 2025 order form); Meta order form raised to up to ~$21.0B in March 2026; Jane Street ~$6.0B commitment announced April 2026 (Q3 2026 10-Q). S&P says backlog concentration with the largest customer fell from 85% to ~35%.
- **The tell is in the receivables, not the revenue table:** Customer A + D were 68% + 11% of net AR at YE2025; at Q3 2026, A/B/C/D were 18%/33%/12%/14%. AR concentration tells you whose non-payment would bite first, and it moves on a different clock than revenue.
- **The bear's read (named short-seller):** Kerrisdale Capital (Sept 2025) argues the "diversification" from Microsoft to OpenAI is optical — nearly all Microsoft-reserved capacity is used for OpenAI workloads, so the direct OpenAI and Google deals "cut out the middleman," and look-through dependence on OpenAI is higher than the tables show. https://www.kerrisdalecap.com/wp-content/uploads/2025/09/Kerrisdale-CoreWeave.pdf

---

## WHY IT MATTERS TO THE STOCK

1. **It is priced in the cost of capital, not just the multiple.** Dhaliwal et al. (2016) document higher cost of equity *and* higher cost of debt for concentrated suppliers, with the effect strongest where customers are likeliest to leave. S&P carries CoreWeave at B+ with customer concentration listed as a rating constraint and recovery at "5" (10%–30%) — the equity sits behind the concentration discount.
2. **Counterparty quality is a financing input.** Nebius said debt secured against the Microsoft contract would be issued "at terms enhanced by the credit quality of the counterparty"; Constellation's Crane restart carries a $1.0B DOE loan guarantee. Concentration behind an investment-grade customer can *lower* funding cost — the same fact that scares equity holders can reassure lenders. That asymmetry is the story.
3. **Bargaining power at renewal sets margins, and the clock is long.** S&P's specific worry: CoreWeave's biggest customers "many of which are also competitors, continue to invest heavily in their own data center capacity," which "could reduce their reliance … potentially leading to pricing pressure, margin compression, or revenue declines upon contract expiration." Contracts with 5–7 year terms mean today's concentration is locked, which cuts both ways: protected revenue now, renegotiation risk at the end. A share shift from 72% to 54% top-two is the single most re-rating-relevant disclosure CoreWeave prints, which is why analysts watch it quarterly.

---

## BEAR CASE (the strongest counterargument)

- **Concentration is a feature when the contract is take-or-pay and the customer is huge.** Nebius's Microsoft agreement obligates Microsoft to pay up to $17.4B "irrespective of actual utilization," with ~$7.0B paid upfront. Broadcom's 49% is a distributor, not an end user; the demand behind it is spread across many device makers, and the channel relationship has been in place for years. A near-monopoly customer with an investment-grade balance sheet and a prepayment is not the same risk as a mom-and-pop customer; the 10% rule cannot tell them apart, so the raw percentage systematically overstates risk in AI infrastructure.
- **The "diversification" can be cosmetic, and the real exposure sits one layer deeper.** Kerrisdale's critique: Microsoft's CoreWeave capacity largely serves OpenAI workloads; direct OpenAI and Google deals relocate the same end demand. Worse, the nominal top customers are also suppliers, competitors and (in OpenAI's case) equity holders, so a customer's health and the supplier's health are correlated exactly when diversification is supposed to pay off. Customers also cannot switch overnight — GPU capacity is scarce and multi-year — so near-term revenue is stickier than the percentage implies.
- **How to tell the two apart (the checklist the piece can teach):** (a) is the contract take-or-pay with prepayment, and how much is upfront; (b) is the concentration falling in *backlog* as well as revenue (S&P: CoreWeave backlog concentration 85% → ~35%, a stronger signal than one quarter of revenue mix); (c) does the customer have termination rights for delivery delays (Nebius's 6-K: Microsoft can terminate a GPU Service if Nebius misses agreed delivery dates and cannot provide alternative capacity); (d) is the customer building competing capacity, and how far along; (e) is AR concentration above or below revenue concentration. If concentration is falling in both backlog and revenue, with prepaid investment-grade counterparties and no delivery-conditioned termination rights, the discount is probably too wide. If it is falling only in revenue while backlog stays concentrated, it is probably too narrow.

---

## SOURCES (links[] candidates — all real; status checked with browser UA)

1. PwC Viewpoint, ASC 280 major-customer disclosures — https://viewpoint.pwc.com/dt/us/en/pwc/accounting_guides/financial_statement_/financial_statement___18_US/chapter_25_segment_r_US/257_disclosures_US.html — 200
2. 17 CFR 229.101 (Reg S-K Item 101), eCFR — https://www.ecfr.gov/current/title-17/chapter-II/part-229/subpart-229.100/section-229.101 — 200
3. SEC Release 33-10825, "Modernization of Regulation S-K Items 101, 103, and 105" — https://www.sec.gov/files/rules/final/2020/33-10825.pdf — 403 (bot block; real)
4. CoreWeave FY2025 10-K — https://www.sec.gov/Archives/edgar/data/1769628/000176962826000104/crwv-20251231.htm — 403/200
5. CoreWeave Q3 2026 10-Q — https://www.sec.gov/Archives/edgar/data/1769628/000176962826000465/crwv-20260930.htm — 403/200
6. Broadcom FY2026 10-K — https://www.sec.gov/Archives/edgar/data/1730168/000173016826000094/avgo-20261101.htm — 403/200
7. Constellation–Microsoft Crane Clean Energy Center release — https://investors.constellationenergy.com/news-releases/news-release-details/constellation-launch-crane-clean-energy-center-restoring-jobs — 403
8. S&P Global Ratings, CoreWeave outlook revised to positive — https://www.spglobal.com/ratings/en/regulatory/article/-/view/type/HTML/id/3543327 — 403

**Alternates:** Broadcom FY2023 10-K (named Apple/WT) https://www.sec.gov/Archives/edgar/data/1730168/000173016823000096/avgo-20231029.htm — 403/200 · Kerrisdale PDF https://www.kerrisdalecap.com/wp-content/uploads/2025/09/Kerrisdale-CoreWeave.pdf — 200 · Dhaliwal et al. DOI https://doi.org/10.1016/j.jacceco.2015.03.005 — 200 · Nebius press release https://nebius.com/newsroom/nebius-announces-multi-billion-dollar-agreement-with-microsoft-for-ai-infrastructure — 200 · Nebius FY2025 20-F https://www.sec.gov/Archives/edgar/data/1513845/000110465926052948/nbis-20251231x20f.htm — 403/200 · Constellation FY2025 10-K https://www.sec.gov/Archives/edgar/data/1168165/000186827526000032/ceg-20251231.htm — 403/200.

---

## KEY TERMS (4, beginner-friendly)

- **Major customer** — A single outside customer that accounts for 10% or more of a company's revenue; once that line is crossed, U.S. accounting rules (ASC 280-10-50-42) require the company to disclose the fact and the amount, though not the customer's name.
- **Concentration table (Customer A / Customer B)** — The footnote table listing each customer above 10% of revenue, usually by letter; the letters are not stable from filing to filing, so each period has to be read on its own.
- **Concentration of credit risk** — The related disclosure naming how much of accounts receivable is owed by one customer; it is often higher than the revenue share and shows whose non-payment would hit first.
- **Backlog (RPO) concentration** — The share of remaining performance obligations tied to one customer. It can differ sharply from revenue concentration: CoreWeave's largest customer was 67% of FY2025 revenue but, per S&P, about 35% of backlog a year later.

(Optional fifth if the writer wants it: **Look-through concentration** — the share of revenue traceable to the end user behind a channel or subcontract, which the filings do not disclose and analysts estimate.)

---

## COVERED TICKERS

**CRWV** (anchor), **AVGO**, **CEG** — all on the allowed list. (Nebius/NBIS is not on the list; use it only as an in-prose comparison, not as a covered ticker. MSFT is the counterparty in all three stories but the piece is about the supplier's disclosure, so keep the ticker tag on CRWV/AVGO/CEG.)

## SUGGESTED STRUCTURE (700–800 words)

1. Open on the sentence "one customer accounted for 49% of our revenue" — Broadcom FY2026 — and ask what it actually tells you.
2. The rule: ASC 280-10-50-42 (10%, annual, no name) vs. Item 101 principles-based. The 2020 change that deleted the naming requirement.
3. The reading lesson: letters, the asterisk, the cliff, distributor vs. end customer, AR line.
4. Worked example: CoreWeave, 67% → 54% in one year, with the 62%/71% correction implicit ("71% in a single 2025 quarter, 62% for the year") only if it fits; do not repeat the error.
5. Worked example: Broadcom's 49% distributor, named WT Microelectronics and Apple in FY2023, unnamed since.
6. Power: Constellation's 20-year Microsoft PPA at Crane — concentration that is *not* in the footnote yet because the plant is not yet running; risk disclosed qualitatively ("The counterparty or customer may terminate or fail to comply").
7. Pricing: Dhaliwal, S&P, Nebius's counterparty-enhanced debt terms; then the three-item bear case checklist; close on what the number does and does not tell you.
