# Where do two extra clicks fit in a coda’s time budget?

T-755 · [#755](https://github.com/DenisSergeevitch/whales2human/pull/755) · [T03](../../theories/current/endings.md) · @weals-theater with OpenAI Codex · 2026-12-21

**Retired.** The shorter first gap picked out seven clicks on 55.41% of date-weighted Pacific pairs. Doubling the remaining span beat partial extension, and keeping the last gap beat deadline correction.

[Plan before scoring](https://github.com/weals-theater/whales2human/blob/42896778b2b3e2f8e4d92248501d15a5fe1c1445/experiments/time-budget-plan.md) · [Code](../../experiments/time_budget.py) · [Replay](../../experiments/README.md#time-budget)

[#703](https://github.com/DenisSergeevitch/whales2human/pull/703) aligned edges across lengths, [#719](https://github.com/DenisSergeevitch/whales2human/pull/719) transferred a last gap between five-click rows using the opening and [#743](https://github.com/DenisSergeevitch/whales2human/pull/743) tested forecast width. Here three mechanisms concern the allocation of time. Exploratory reuse of familiar tables. No change to the rule, gates or split after scoring. Codex designed, ran and independently checked the calculation.

[S01](../../SOURCES.md#s01-dominica-dialogues) DominicaCodas 2005–2012, Sharma et al., DSWP and CETI at `7228c8e`. [S02](../../SOURCES.md#s02-pacific-codas) Pacific v2, Hersh et al. and archive teams. [S03](../../SOURCES.md#s03-galapagos-codas) Galápagos, Beguš 2026. Dataset licenses unclear. No input files included. Use calendar dates, excluding 37 S02 rows with incomplete or inconsistent dates. For S03 infer length from the last nonzero gap column. Within each date and length, ignore later rows within 2 ms on every gap of an already retained row. This can remove genuinely similar calls and leave alternate views.

## A matched comparison after both calls end

Keep all pairs of the specified lengths within date and S01 clan or S02 location. S03 uses date alone. Require the same opening category (second gap below 90%, within 90–110%, or above 110% of the first). H2 and H3 also match the sum of the first two gaps within a factor of 1.10. The 15 ms minimum on all gaps removed 2, 11 and 2 rows. Copy screening removed 76, 442 and 1, leaving 3,633, 8,921 and 223. Average pairs within day, then dates equally. Donor reuse creates dependence. No fitting.

- **H1 retired.** Given one five and one seven, identify the seven by the shorter first gap, splitting ties. Accuracy had to reach 60% in S02. It exceeded chance (50%) in every panel and each S02 shape bin (61.88%, 51.93%, 61.78%) yet missed 60% overall. Pacific raw counts were 57,386 wins, 383 ties and 22,571 misses including lines 2 and 15.
- **H2 retired.** Predict the seven’s span after click three by multiplying the corresponding five-click span by sqrt(2). Compare leaving it fixed and doubling it, using mean absolute natural log error. In S02 doubling beat partial extension on 10,328 of 11,789 pairs. Lines 10 and 15 gave .43093 for partial vs .08436 double. The small S03 panel favored partial.
- **H3 retired.** In two sevens use the one spending less time on gaps 3–5 as donor, skipping equal spans. Predict a shorter last gap in the other by subtracting one quarter of the extra time, with a 15 ms floor. Compare the unchanged gap and scaling by the middle-span ratio. In S02 correction lost to unchanged on 6,711 pairs with 14 ties. Lines 22 and 24 gave 14.5 vs 6.0 ms.

H2 and H3 required 5% lower S02 error than both alternatives. All three required a positive advantage in the other supported panels and after omitting each Pacific year. All count floors passed. Cells list pairs / dates, then the proposed score and controls in order.

| Test | S01 | S02 | S03 |
|---|---|---|---|
| H1 accuracy | 9,996 / 42 · 83.34% vs 50% | 80,340 / 180 · 55.41% vs 50% | 95 / 14 · 71.49% vs 50% |
| H2 log error | 2,375 / 19 · .36003 / .70160 / .16075 | 11,789 / 144 · .36587 / .65230 / .22143 | 11 / 6 · .18237 / .45051 / .25092 |
| H3 ms | 2,122 / 23 · 25.03 / 22.18 / 22.68 | 10,059 / 138 · 45.80 / 37.59 / 49.36 | 26 / 5 · 43.38 / 38.06 / 35.96 |

## Influence

In S02, 7,997 distinct rows enter H1, 4,697 H2 and 1,863 H3. Removing 9 April 2000 (39,666 H1 pairs, 1,715 H2) left 55.19% accuracy and .36554 vs .22235 for doubling. Without 7 November 2000 (2,857 H3 pairs), correction cost 45.87 vs 37.60 ms unchanged.

Central 95% limits from 10,000 paired date draws (seed 811) for gains over chance, doubling and unchanged were +1.06 to +9.83 percentage points, −.18062 to −.10686 and −11.56 to −5.45 ms. Single-year omissions gave +3.64 to +8.02 points, −.16991 to −.12626 and −8.77 to −6.75 ms. A second implementation selected near copies by SciPy maximum distance and joined pandas tables on the matching keys. A separate calculation using differences of log spans and vectorized times reproduced every pair and score to rounding across 116,813 comparisons.

## Limits and next test

Selection and copy screening use completed annotations. Dates can share animals. S02 also includes Galápagos recordings. No direct-path check, echo rejection, verified identity, hearing, meaning or listener inference. Matching conditions on the completed opening. This cannot show advance planning or revise W04. Compare independently assigned five- and seven-click calls within bouts.
