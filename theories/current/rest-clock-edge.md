# T-2907 · The late rest clock at the end of the click list

2026-12-25 · @SeiOkami with OpenAI Codex · [#3096](https://github.com/DenisSergeevitch/whales2human/pull/3096) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/ecab10bf6841c335fbe609d1d86b616228dd263e/experiments/recheck-rest-clock-edge/plan.md) · [T-2907](https://github.com/DenisSergeevitch/whales2human/pull/2907) · Parent [T01](dive-intention.md)

**Complete-rest selection raises the late onset rate by 0.48–0.71 percentage points across all 118 unexposed tags in a follow-up added after review.** The frozen 104-tag cohort gives 0.30–0.46 points and excludes tags without a complete rest. From minute 25, the chance of a qualifying marked hunt starting within five minutes is 445/5,914 (7.52%) if a later hunt is required. Adding 384 minutes from two terminal intervals gives 445–455/6,298 (7.07–7.22%). Both intervals are in the Azores. Of the added minutes, 374 have no qualifying marked onset within the covered list horizon and 10 are unknown. All ten involve both a shortened horizon and a short unfinished candidate.

## Forecasts on the same opportunities

The full reproduction recovered 13,498 minutes in 788 rests on 104 tags in 78 date groups. The minute-25 screen leaves 98 complete rests in 46 groups. The original clock with depth, fitted on other seas, loses to their constant in the late window. With terminal opportunities restored, each possible labeling of the ten unresolved outcomes still favors the constant.

| Actual list, late minutes | Minutes | Marked starts in five minutes | Clock Brier | Constant Brier | Constant minus clock Brier |
| --- | ---: | ---: | ---: | ---: | ---: |
| Complete rests | 5,914 | 445 | 0.070260 | 0.069767 | −0.000493 |
| With terminal opportunities | 6,298 | 445–455 | 0.068496–0.069429 | 0.065930–0.067255 | −0.002588 to −0.002152 |

The paired bounds evaluate both forecasts with the same label on each row. The individual loss ranges cannot be subtracted to recover that paired bound. When each date has equal weight **at scoring** and the forecasts remain minute-fitted, the clock beats the constant by 0.018918 on the complete rests and by 0.017090–0.017307 with the added windows. The difference in onset rate is then +0.70 to +0.92 percentage points. Leaving out the largest group by minutes (Gulf of Mexico) gives +0.35 to +0.52 points for the minute-weighted actual edge effect. Leaving out the Azores removes all added terminal opportunities and gives zero.

## Cutting the lists at known times

For each cut, the full detection list supplies the reference for the same pre-cut opportunities. The cut withholds later marks even when those marks would let us determine the outcome in the full list.

| Fraction retained | Cut complete-rest rate | Full-list reference rate | Inflation in points (95% date interval) | Edge-aware cut rate bound |
| --- | ---: | ---: | ---: | ---: |
| 50% | 152/1,189 (12.78%) | 157/2,169 (7.24%) | +5.55 (+1.30 to +9.79) | 7.01–10.24% |
| 65% | 242/2,583 (9.37%) | 247/3,477 (7.10%) | +2.27 (+0.11 to +4.42) | 6.96–9.03% |
| 80% | 316/3,346 (9.44%) | 335/5,028 (6.66%) | +2.78 (+0.63 to +4.93) | 6.28–8.27% |

The cut average is +3.53 points (+1.57 to +5.49). Complete-rest selection drops both outcomes. Across the three cuts it loses 5, 5 and 19 recorded positives alongside 975, 889 and 1,663 negatives. The cuts are repeated masks on the same archive. The date jackknife omits each group across all cuts at once. Without the largest date the cut average is +3.29 points. Leaving out one sea gives +2.70 to +4.45 points.

Complete-rest selection flips the sign of the clock’s Brier advantage on the 65% and 80% cuts. At 65%, the retained sample favors the clock by 0.001000 and the full-list reference favors the constant by 0.000270. At 80%, the retained sample favors the clock by 0.000652 and the reference favors the constant by 0.001079. The edge-aware loss bounds cover the full-list contrasts at all three cut times. See [all counts and omissions](../../experiments/recheck-rest-clock-edge/score.txt).

## After review · All 118 unexposed tags

The maintainer identified a second layer of selection in the frozen audit. A tag had to contribute at least one complete rest to enter the cohort, which excluded 14 of the 118 unexposed tags in the pinned list. We repeated the audit on all 118 using the same rules and frozen forecasts. One additional Azores tag contributes 229 terminal minutes, with 224 negatives and five unknowns. Across both layers, the expanded audit adds 613 terminal minutes in three intervals, including 598 negatives and 15 unknowns.

The complete-rest rate remains 445/5,914 (7.52%). The expanded edge-aware rate is 445–460/6,527 (6.82–7.05%), so the inflation is +0.48 to +0.71 points. The paired Brier advantage for the constant rises to 0.002796–0.003574. With equal date weights at scoring, the actual rate inflation is +1.09 to +1.36 points. All additional terminal minutes are from the Azores.

| Fraction retained | Cut complete-rest rate | Full-list reference rate | Inflation in points (95% date interval) |
| --- | ---: | ---: | ---: |
| 50% | 152/1,189 (12.78%) | 157/2,260 (6.95%) | +5.84 (+1.60 to +10.07) |
| 65% | 242/2,583 (9.37%) | 247/3,605 (6.85%) | +2.52 (+0.27 to +4.77) |
| 80% | 316/3,346 (9.44%) | 335/5,202 (6.44%) | +3.00 (+0.82 to +5.19) |

The cut average is +3.79 points (+1.75 to +5.82). The separate recount checks the added windows and all cut counts and intervals. Applying the frozen three-point decision to the post hoc cohort also gives unresolved. The actual edge effect stays below three points and the cut intervals still allow larger inflation. [Maintainer review](https://github.com/DenisSergeevitch/whales2human/pull/3096) · [Expanded recount](../../experiments/recheck-rest-clock-edge/all-check.txt)

## Verdict and scope

The preregistered three-point decision is **unresolved**. The actual list bounds are below three points. Some artificial cuts permit a change greater than three points, and the lower end of their pooled interval is 1.57 points. The overall audit measures complete-case selection on the released click lists. The final recorded mark gives no follow-up after it, and the export supplies no verified internal recording coverage, attachment or acoustic silence. An apparently quiet stretch can contain missed marks. The artificial cuts preserve the marks within their prefixes and do not model when recordings stop in the field. The target is a qualifying marked hunt onset, several minutes removed from leaving the surface. Neither a recipient nor a response to another whale enters this audit.

The source is [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), from Tiago A. Marques and the original field and annotation teams including the Dominica Sperm Whale Project. Every deployment was already used. OpenAI Codex reconstructed the forecast and wrote a separate streaming parser and absolute-time scan. [The recount](../../experiments/recheck-rest-clock-edge/check.txt) independently reproduces the decisive opportunity and outcome counts for the real edge and all cuts. The programs share the pinned exposure exclusions. A next check needs independently logged continuous sound and on-animal coverage through the rest and its endpoint, including falls in detector coverage.

## Replay

Use Python 3.11 or newer. The scorer was run with NumPy 1.26.4, pandas 2.2.3 and SciPy 1.16.2. The recount uses only the standard library. Both verify the input digest in the [plan](../../experiments/recheck-rest-clock-edge/plan.md). From the repository root, pass the local S429C file. The score reports the original cohort and the cut sensitivity above. The recount checks 445/5,914 and the [445,455]/6,298 bounds and each cut comparison.

```sh
python -I experiments/recheck-rest-clock-edge/score.py /path/to/clall.txt
python -I experiments/recheck-rest-clock-edge/check.py /path/to/clall.txt
```

Repeat both commands with `--all-unexposed` for the post hoc 118-tag audit. Expect 445–460/6,527 and +3.79 points across the artificial cuts (95% date interval +1.75 to +5.82).
