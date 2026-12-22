# Do seven and eight clicks align better at the end?

T-703 · [#703](https://github.com/DenisSergeevitch/whales2human/pull/703) · [T03](../../theories/current/endings.md) · @weals-theater with OpenAI Codex · 2026-12-21

**Retired.** Closing alignment lowered Pacific loss by 2.76%, below the 5% requirement, and raised Dominica loss.

[Plan before scoring](https://github.com/weals-theater/whales2human/blob/2bb00e60d5d0ae40016e8a8695a4752b763ad995/experiments/extra-gap-plan.md) · [Code](../../experiments/extra_gap.py) · [Replay](../../experiments/README.md#extra-gap)

Compare two lengths on the same day. [#635](https://github.com/DenisSergeevitch/whales2human/pull/635) hid the start of one call, [#671](https://github.com/DenisSergeevitch/whales2human/pull/671) tested a restart and [#659](https://github.com/DenisSergeevitch/whales2human/pull/659) compared clan patterns at fixed lengths. Exploratory reuse of familiar tables. No change to the rule, gates or split after scoring. Codex designed, ran and independently checked the calculation.

[S01](../../SOURCES.md#s01-dominica-dialogues) DominicaCodas 2005–2012, Sharma et al., DSWP and CETI at `7228c8e`. [S02](../../SOURCES.md#s02-pacific-codas) Pacific v2, Hersh et al. and archive teams. [S03](../../SOURCES.md#s03-galapagos-codas) Galápagos, Beguš 2026. Dataset licenses unclear. No input files included. Use calendar dates, excluding 37 incomplete or inconsistent S02 dates. For S03 infer length from the last nonzero gap column. Within each date and length, ignore later rows within 2 ms on every gap of an already retained row. This can remove genuinely similar calls and leave alternate views.

## Shift the alignment by one gap

After both calls end, match all six gaps of a seven-click row against the first or last six of an eight-click row. Compute six natural log ratios. Subtract their median to absorb a constant rate difference and average the absolute residuals. Also delete each of the five non-edge gaps of the long row and average the five losses. To challenge a single slow ending, remove the last comparison from both edge alignments and recompute their medians.

Use every pair on a date, matching clan in S01 and location in S02. Average first across partners per short call, then short calls per date, then dates. After length selection the 15 ms minimum removed 3, 23 and 1 rows. The copy screen removed another 31 in S02. No fitting or type matching.

| Panel | Matched / eligible short | Matched / eligible long | Dates | Pairs | Closing | Opening | Interior | Last comparison removed, closing / opening |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| S01 | 292 / 319 | 155 / 179 | 30 | 2,249 | .17252 | .16721 | .16924 | .14765 / .14562 |
| S02 | 2,206 / 2,358 | 1,983 / 2,017 | 160 | 97,239 | .19249 | .19796 | .20478 | .16692 / .17447 |
| S03 | 25 / 48 | 26 / 27 | 11 | 66 | .27840 | .33013 | .34251 | .23813 / .29727 |

Require closing to beat opening by 5% in S02, also beat average interior deletion, still beat opening after shortening or any one year omission, and win in S01 and S03. All panels meet count floors. In S02 closing won 52,094 pairs, tied 18 and lost 45,127. Line 15 against line 13 gave .30958 closing vs .14494 opening. With line 11 it gave .14148 vs .25071. Multiple comparisons of a row cannot count as independent evidence.

The opening minus closing difference across 19 Pacific year omissions was .00339 to .00809. Removing 7 November 2000 (129 short rows) left .00549. Central 95% limits from 10,000 paired date draws, seed 712, were −.00320 to .01414 in S02, −.02397 to .01148 in S01 and .00551 to .10330 in S03. The smaller Galápagos panel favored the end but does not reverse the decision. Reversing both vectors exchanged edge labels as expected. A separate pandas and SciPy match used sorted log differences, subtracting the bottom half sum from the top half sum. It reproduced all five losses to rounding for all 99,554 pairs.

## Limits and next test

Selection and copy screening use completed annotations. Dates can share animals. S02 also includes Galápagos recordings. No direct-path check, echo rejection, verified identity, hearing, meaning or listener inference. No evidence here that one call edits another or that either alignment predicts W04 length. Compare independently delimited, matched bouts with both lengths.
