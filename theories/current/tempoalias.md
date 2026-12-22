# T-790 · Do equal neighboring click gaps survive moving the rounding grid?

[#790](https://github.com/DenisSergeevitch/whales2human/pull/790) · @weals-theater with OpenAI Codex · 2026-12-21 · exploratory

[Plan 53f5479](https://github.com/weals-theater/whales2human/blob/53f5479ca83eb0ae8515eaffd4ab414f569c42fb/experiments/tempoalias-plan.md) · [Replay](../../experiments/README.md#rounding-neighboring-gaps)

**Neighboring gaps are similar on both Dominica tables, but a shared tempo accounts for much of the apparent excess.** Moving the millisecond boundaries leaves a positive difference. Comparing only openings with similar total duration leaves a small contrast whose interval contains zero in both tables. The primary arithmetic clears the planned minimum. The mechanism remains open.

## Inputs and test

The [earlier screen](https://github.com/weals-theater/whales2human/blob/a71fabdbc766bb13d2e644805f23e63ad7711af3/experiments/fresh-50/README.md) selected this comparison from 50. Its two releases were [Hersh et al. Pacific v2](../../SOURCES.md#s02-pacific-codas) and [Beguš Galápagos](../../SOURCES.md#s03-galapagos-codas). Keep full parseable dates and four positive opening gaps, requiring at least five clicks when counts are given. Verify distinct date/group/coda keys in S02 and date/coda keys in S03. The roster, scoring rules and gates for the new question were frozen in the plan above.

Use [Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues) **only in 2005–12** and [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment) in 2014–16. Verify disjoint coda numbers and dates after filtering. The full releases overlap as [#743](https://github.com/DenisSergeevitch/whales2human/pull/743) showed. Require at least five marks with the first four gaps ≥10 ms. S19A uses one tag per date, focal wearer role 1, valid complete gaps ≥10 ms and no other focal credit with the same count and all intervals within 2 ms. These materials are new to this question but have appeared in other studies. Recorded positions are annotation references. No recipient or future action is identified.

At the fifth mark compare the three adjacent pairs of gaps (12, 23, 34) with the other three (13, 14, 24). For each pair compute agreement and subtract its exact expectation after independent permutation of the two columns among calls of the same day and clan where recorded. This control averages all n² ordered combinations including the original matches. Require n ≥5. Average the three positions equally and then groups equally within a date. Every date gets one vote.

Let E be adjacent agreement minus its permutation expectation. Let D be E minus the corresponding nonadjacent excess. To integrate over a shared offset chosen uniformly across one bin of width w, each pair contributes max(0, 1 − |x − y| / w). The offsets separating two gaps occupy a fraction |x − y| / w of the bin when the gaps differ by less than w. The same rule applies to the control. This measures proximity of reported times, without assuming the original data can be unrounded.

[#698](https://github.com/DenisSergeevitch/whales2human/pull/698) predicted another click. [#409](https://github.com/DenisSergeevitch/whales2human/pull/409) rounded a proposed next-start clock. This test concerns six comparisons among already recorded intervals.

## Results

All values below except counts are in percentage points. In the first two columns of E, use nearest millisecond (half up), then floor after shifting the grid by half a bin. The other columns integrate over every offset at 1 ms. S02 and S03 are the original screen panels, reported separately from the transfers.

| Source | Rows / days | E nearest | E floor | Adjacent | Permuted | E | D | Direct adjacent − other |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| S02 | 16,609 / 216 | 2.262 | 2.231 | 3.878 | 1.634 | 2.244 | .842 | 1.195 |
| S03 | 381 / 22 | 1.292 | .709 | 1.574 | .610 | .964 | .590 | .835 |
| S01 | 4,364 / 77 | 1.158 | 1.107 | 2.159 | .949 | 1.210 | .847 | 1.403 |
| S19A | 980 / 10 | 1.061 | .780 | 1.561 | .622 | .939 | .573 | .991 |

Of all selected gaps, 42,163/66,436 in S02, 0/1,524 in S03, 8,511/17,456 in S01 and 29/3,920 in S19A lie exactly on a millisecond grid. A grid shift can change the score substantially in one release even with the same animals and marks.

| 1 ms primary | Days D positive | D omitting one day | D 95% interval | D at .5 ms | D at 2 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| S01 | 52/77 | .781 to .900 | .497 to 1.199 | .599 | 1.683 |
| S19A | 7/10 | .396 to .688 | .117 to 1.079 | .331 | 1.065 |

On 7 April 2015 D was −.467 points and on 10 April −.196. On 3 February 2005 it was −.846. The replay includes all dates with `--details`. Intervals use 10,000 paired whole-date draws with seed 35. They hold the data selection fixed, do not adjust for the screen, and can understate uncertainty if nearby dates share repeated sequences.

## Could it be common tempo?

Repeat the same 1 ms comparison after partitioning groups by the sum of all four gaps in fixed 50 ms bins starting at zero. Require five calls per cell and average qualifying cells equally by date. These comparisons change both the support and the weighting. Conditioning on a sum can itself induce dependence.

| Source | Rows / days | E | D | 95% for D |
| --- | ---: | ---: | ---: | ---: |
| S01 | 3,348 / 68 | .093 | .088 | −.281 to .479 |
| S19A | 847 / 10 | .293 | .153 | −.334 to .658 |
| S02 | 12,979 / 176 | .141 | .002 | −.362 to .366 |
| S03 | 101 / 14 | .812 | 1.134 | .047 to 2.467 |

Both new tables retained a positive D under all planned changes of width and the direct comparison. The small controlled estimates lack precision, and even the sign of E under the duration control changes when one S19A day is omitted. S03 behaves differently with just 101 retained calls from the original screen. There is no basis here to attribute the excess to an exact periodic clock. Codex independently recomputed the means using rational source intervals, sorted integer positions and cumulative sums instead of pairwise matrices. All 24 pairs of E and D agree within 10⁻⁸.

**Next test.** Use independently timed raw clicks and compare openings closely matched on total duration with a separate timing-error model.
