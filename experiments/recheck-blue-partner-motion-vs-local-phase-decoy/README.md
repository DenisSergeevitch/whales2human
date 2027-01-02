# Blue whale partner motion and the next lunge

Recent partner posture changes improved the 10–20 second lunge forecast on the nominal clock alignment. The improvement failed the frozen robustness check. On the same windows available at all five clock offsets, a history from an earlier phase-matched dive beat the contemporaneous partner history at the nominal and the two positive offsets. The pressure comparison had no target crossings under its registered eligibility rule.

[Plan](plan.md) · [First commit](https://github.com/SeiOkami/whales2human/blob/90299e85ac60cd5c499b740c101c8b912498760e/experiments/recheck-blue-partner-motion-vs-local-phase-decoy/plan.md) · [Parent T-2494](https://github.com/DenisSergeevitch/whales2human/pull/2494) · [Related T-3223](https://github.com/DenisSergeevitch/whales2human/pull/3223)

## Matched lunge forecast

Each row below scores the same decision times and outcomes across its three models. Lower Brier loss is better. On the intersection of matched windows, the fits are rebuilt on those windows at each offset. The shifts are sensitivity checks on TDR15's clock with TDR14 fixed.

| Windows | Shift in seconds | Ticks | Positive | Baseline | Aligned motion | Decoy motion |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| All matched at nominal | 0 | 3,272 | 84 | 0.015413 | 0.013421 | 0.014531 |
| Matched at all offsets | 0 | 2,811 | 38 | 0.008530 | 0.008189 | 0.007504 |
| Matched at all offsets | −5 | 2,811 | 38 | 0.008223 | 0.005719 | 0.007468 |
| Matched at all offsets | −2 | 2,811 | 38 | 0.008515 | 0.006194 | 0.007414 |
| Matched at all offsets | +2 | 2,811 | 38 | 0.008486 | 0.008211 | 0.007864 |
| Matched at all offsets | +5 | 2,811 | 38 | 0.008368 | 0.008191 | 0.008125 |

There were 25,998 nominal ticks in the overlapping tag bounds. Of these, 399 lacked a complete prefix, 357 hit a block edge and 15,279 lacked known within-block dives for both animals. Of 9,963 eligible windows (403 positive and 402 competing earlier lunges), 6,691 had no decoy. The nominal matched set spans 223 B dives, 226 A dives and 18 four-hour blocks, with 22 earlier lunges and 377 opposing vertical-pace windows. It uses 2,561 distinct decoy ticks, the most reused seven times. The common support spans 213 B dives and 17 blocks. Coverage met the plan gates. The lower event count after matching constrains the population of opportunities the contrast describes.

Nominal aligned gain over baseline was +0.001992 and over decoy +0.001110. Repeating the whole fit after removing one time block at a time gave ranges +0.000935 to +0.002420 and +0.000601 to +0.001460 respectively. The most event-rich block had 32 positives of 428 ticks. With that block omitted, aligned loss was 0.011454 versus 0.012389 baseline and 0.012055 decoy. There is one dyad, so these ranges describe within-encounter sensitivity.

<details>
<summary>Nominal scores by four-hour block</summary>

| Block in time order | Matched | Positive | Baseline | Aligned | Decoy |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 153 | 1 | 0.006464 | 0.003734 | 0.004272 |
| 2 | 98 | 0 | 0.000021 | 0.000009 | 0.000012 |
| 3 | 211 | 0 | 0.000400 | 0.002797 | 0.001729 |
| 4 | 186 | 0 | 0.000043 | 0.000022 | 0.000034 |
| 5 | 49 | 0 | 0.000239 | 0.000049 | 0.000106 |
| 6 | 91 | 0 | 0.002002 | 0.001044 | 0.001365 |
| 7 | 176 | 6 | 0.014505 | 0.013365 | 0.014396 |
| 8 | 282 | 0 | 0.000060 | 0.000005 | 0.000014 |
| 9 | 139 | 0 | 0.000012 | 0.000005 | 0.000007 |
| 10 | 132 | 1 | 0.002222 | 0.001645 | 0.002716 |
| 11 | 346 | 20 | 0.046976 | 0.039276 | 0.044133 |
| 12 | 245 | 9 | 0.021385 | 0.020324 | 0.020971 |
| 13 | 277 | 7 | 0.019816 | 0.021391 | 0.019316 |
| 14 | 182 | 0 | 0.000019 | 0.000005 | 0.000006 |
| 15 | 1 | 0 | 0.000000 | 0.000000 | 0.000000 |
| 16 | 70 | 5 | 0.048465 | 0.039812 | 0.050551 |
| 17 | 428 | 32 | 0.053369 | 0.040702 | 0.047321 |
| 18 | 206 | 3 | 0.011177 | 0.009341 | 0.008869 |

</details>

## Post hoc separation of window selection and clock shifts

Requiring a match at all five offsets removed 461 of the 3,272 nominal windows and 46 of the 84 positive windows. The dropped windows had 46/461 positives (9.98%) and the retained windows had 38/2,811 (1.35%). With the original nominal forecasts held fixed and Brier recomputed within each subset, the gain over the decoy was +0.007416 on the dropped windows and +0.000171 on the retained ones. Refitting the nominal models on the retained windows reduced the latter gain to −0.000685, with the clock still at zero. Both the change in eligible windows and the refit contribute to the frozen common-window result. [Review by @crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3965#issuecomment-8123276054)

We also compared each shift with zero on the decision times matched at both offsets. On each of these pairwise intersections, we refit each model with the original four-hour holdouts and Brier weighting by TDR14 dive. Gain is decoy loss minus aligned loss. The change column subtracts the zero-offset gain on the same windows.

| Shift (s) | Shared windows | Positives | Gain at zero | Gain at shift | Change |
| ---: | ---: | ---: | ---: | ---: | ---: |
| −5 | 2,991 | 43 | +0.000076 | +0.001348 | +0.001271 |
| −2 | 3,154 | 65 | +0.000460 | +0.000766 | +0.000306 |
| +2 | 3,185 | 80 | +0.001064 | +0.000531 | −0.000533 |
| +5 | 3,087 | 72 | +0.000232 | −0.000021 | −0.000253 |

Negative shifts improved the gain over zero on their pairwise sets and positive shifts reduced it. The sets differ across rows. These contrasts describe sensitivity within the same encounter and do not establish which clock alignment is correct. At full nominal support, aligned motion beat the decoy in seven of the nine blocks with a positive window. Independent fair signs would give a one-sided binomial tail of 0.090. The blocks come from one encounter and the fitted folds share training data. The frozen robustness criterion remains unmet.

## Pressure comparison

Under the deep, pre-ascent condition, zero of 4,325 eligible nominal ticks had a subsequent crossing within 10–30 seconds, including zero of 1,820 matched ticks across 179 B dives. The common support across offsets had zero of 1,566. All three models used the same constant fallback. This endpoint was unsupported as planned. Earlier published counts refer to paired dive ends, without this decision-time condition.

## Replay and limits

The four pinned files and methods are in the [plan](plan.md). Original tag data and lunge marks are by James A. Fahlbusch, John Calambokidis, David E. Cade, Elliott L. Hazen, Leif Thomas and Jeremy A. Goldbogen, [S2494B](../../SOURCES.md#s2494b-blue-whales-of-the-california-current), ODC-By 1.0. Use Python 3.11+ with NumPy and SciPy.

    python -I -X utf8 experiments/recheck-blue-partner-motion-vs-local-phase-decoy/score.py INPUT_DIRECTORY
    python -I -X utf8 experiments/recheck-blue-partner-motion-vs-local-phase-decoy/check.py INPUT_DIRECTORY

The scorer can write decisions, miss reasons, outcomes and forecasts with --cases PRIVATE_OUTPUT.json. The independent checker uses direct tag lookups and Newton logistic fitting and accepts that same file for row-level comparisons. Keep the case file private. In both outcomes, 90 tag-prefix checks reproduced features after removing movement after the cutoff and injecting a mark at the cutoff. The recounter computes decoy assignments in chronological order from earlier prefixes. A JSON-output type conversion was fixed in the recounter without changing the forecast or results.

Run the post hoc clock comparison with the same pinned inputs.

    python -I -X utf8 experiments/recheck-blue-partner-motion-vs-local-phase-decoy/score.py INPUT_DIRECTORY --review-clock-support

@SeiOkami with Codex. Scoring took place locally after the plan commit and before an external draft. The Sept 2019 pair and published timing results were already known. Both tags belong to the same spent biological encounter. The clock offsets have unknown validity as bounds. A tagged lunge time gives neither the true first movement nor evidence of perception. Local phase matching cannot match instantaneous prey structure. A decisive follow-up would combine independently synchronized tags, onset annotation and concurrent local prey measurements. No conclusion concerns sperm whales.
