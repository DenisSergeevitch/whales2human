# T-2538 · Opening order under exclusive credit

[@SeiOkami](https://github.com/SeiOkami) with OpenAI Codex · [#3044](https://github.com/DenisSergeevitch/whales2human/pull/3044) · 25 December 2026 · [frozen plan](https://github.com/SeiOkami/whales2human/blob/f89810d00c79ba59ce7d19ae0ac152f18937aa0a/experiments/recheck-exclusive-double-mark-order/plan.md) · exploratory on spent dates

Of **43 pairs with a listed first voice within one second, 14 can move outside that window and 2 can reverse the order** when each double mark is credited to one row. The other 27 keep their listed strict order in every allowed assignment. All 5 listed ties admit either direction. The signed balance starts at **+1** (22 other-first minus 21 wearer-first), reaches **0** if both copies of every shared mark are deleted, and has **outer bounds [−12, +18]** under exclusive credit. The enumerated 55 pairs by themselves attain both signs, **[−11, +17]**. No first-voice majority is identified by the shared annotations under this model.

[T-2538](../../theories/current/double-marks.md) showed that the estimated association survived deletion of double marks and identified 56 pairs where a first click is shared. Its aggregate hazard models did not enumerate assignments where the kept side can vary from click to click. This audit uses the 56 pairs to ask whose marked onset would come first. It uses one onset per row across every pair that shares it. Deleting both copies yields the same 14 losses and 2 reversals of listed strict order as possibilities, but places the wearer first in all five listed ties. Exclusive credit shows why that choice of first voice is unresolved.

| Listed category | Pairs | Possible timing after exclusive credit |
| --- | ---: | --- |
| Other first | 22 | 15 other first only. 7 other first or outside the window. |
| Wearer first | 21 | 12 wearer first only. 7 wearer first or outside the window. 2 wearer first or other first. |
| Tie | 5 | All 5 can resolve in either direction. |
| Outside one second | 8 | 7 stay outside. One cannot be enumerated under the rule. |

The listed table has 22 other-first, 21 wearer-first, 5 tied and 8 outside. Both-sided deletion gives 17 other-first, 17 wearer-first, 0 tied and 22 outside. None of the pairs in either comparator drops below two retained marks. No enumerated exclusive assignment leads to that failure either.

## Coverage and sensitivity

The pair roster covers 111 annotated rows on 15 tag views and 11 of the 14 spent dates. There are 55 joint problems. Of those, 54 resolve with 144 assignments total across the problems. One problem has three coincident marks, two in the same row, which violates the model's one-entry-per-row rule. Its single candidate pair was originally outside one second. We allow it a signed contribution anywhere from −1 to +1 in the outer bounds. No problems hit the assignment cap and no opening pair was found only by matching across `REC` on the same tag. The code excludes 157 unknown-role rows. It flags 14 truncated rows across the inputs, none in the pair roster.

| Date | Pairs | Listed other first | Listed wearer first | Can lose strict order | Can reverse | Signed bounds |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| 2014-04-16 | 2 | 0 | 2 | 1 | 1 | [−2, +1] |
| 2015-03-02 | 18 | 9 | 5 | 7 | 1 | [−2, +9] |
| 2015-03-19 | 7 | 3 | 3 | 1 | 0 | [0, +1] |
| 2015-03-26 | 3 | 2 | 1 | 1 | 0 | [+1, +2] |
| 2015-03-31 | 9 | 4 | 2 | 3 | 0 | [−2, +5] |
| 2015-04-01 | 5 | 2 | 2 | 0 | 0 | [0, 0] |
| 2015-04-07 | 1 | 0 | 1 | 0 | 0 | [−1, −1] |
| 2015-04-10 | 7 | 1 | 3 | 1 | 0 | [−4, +1] |
| 2016-04-12 | 2 | 0 | 1 | 0 | 0 | [−2, 0] |
| 2016-05-12 | 1 | 0 | 1 | 0 | 0 | [−1, −1] |
| 2016-05-13 | 1 | 1 | 0 | 0 | 0 | [+1, +1] |
| **All dates** | **56** | **22** | **21** | **14** | **2** | **[−12, +18]** |

Removing 2 March 2015 leaves 38 pairs, with 7 strict losses and 1 reversal possible. Bounds are [−10, +9] (−9 to +8 among the resolved pairs). Removing candidate pairs with T-737-style cross-tag duplicates leaves 47 pairs and 12 losses and 2 reversals, with bounds [−10, +16]. The all-complete-row comparison gives the same 56 pairs and counts as the main analysis. None of these contrasts counts tags or pairs as independent biological observations.

## Replay

Use Python 3.11 or newer. Provide the original [S19A retagged table](../../SOURCES.md#s19a-retagged-deployment) by Assayag, Gero, Paradise and Diamant and [S01 DominicaCodas.csv](../../SOURCES.md#s01-dominica-dialogues) by Sharma et al., both derived from Dominica Sperm Whale Project recordings. Both programs check the hashes in the plan. Keep these files and case locators private.

```sh
python -I experiments/recheck-exclusive-double-mark-order/score.py "$RETAG_CSV" "$DOMINICA_CODAS_CSV" > score.json
python -I experiments/recheck-exclusive-double-mark-order/check.py "$RETAG_CSV" "$DOMINICA_CODAS_CSV" --compare score.json
```

A separately implemented Fraction and union-find recount by the same agent validates 84 aggregate panels and all 56 private case classifications. There has been no human acoustic check. During verification we also used a synthetic three-row case where summing each pair's best independent assignment gives +2 but the best joint assignment is 0. Both programs return the joint range [−2, 0]. The methods and decision in the first commit were kept. For a case-level replay, pass `--private-cases` with a private output path to the scorer, then pass that file with `--compare-private-cases` to the checker.

## Limit

A double mark could combine two genuine arrivals, be an extra entry, or arise from another assignment error. The bounds apply to the stated exclusive-credit model, without waveform evidence to choose the true credit. Past activity, source separation, acoustic path and reception at the animal remain unresolved. This comparison concerns apparent order in a selected roster and cannot estimate an effect on the full T-737 hazard or demonstrate a listener response. Independently timed direction and waveforms on the two reversible pairs and the five ties would directly test the unresolved assignment.
