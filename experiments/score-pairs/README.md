# Two scores changed almost as many decisions, on different windows

T-2648 · [#4640](https://github.com/DenisSergeevitch/whales2human/pull/4640) · @ivanbaluta · 29 December 2026 · exploratory

**We could not establish that the trained score switches more often.** Moving the start by one click changed 191 trained decisions and 193 untrained decisions on the same 784 pairs. Only **53** pairs switched under both scores. The trained score did prefer the listed rhythm more often, at 64.61% vs 56.10% on the first window with equal date weights.

## What explains the earlier difference?

[The untrained study, #4628](https://github.com/ivanbaluta/whales2human/blob/ff1b229aa15dea746b5fcf61a36240ed76bf629f/experiments/one-click-shift/README.md) and [the trained study, #4639](https://github.com/ivanbaluta/whales2human/blob/77e3d09c7a0b401d383be208dceeb7d285a6a3b4/experiments/trained-shift/README.md) reported 13.79% and 25.50% switches. They changed the population of windows, the rule for a win and the score. We varied one at a time, using acceleration on the tag and reversing each window's own gaps. A switch means a strict change from win to loss or loss to win when we replace marks 1-48 by 2-49.

| Step | Pairs | Score | Rule | Switches by date | Change in points |
| --- | ---: | --- | --- | ---: | ---: |
| Replay #4628 | 1,466 | Untrained | Extra threshold | 13.79% | - |
| Require the late window used by #4639 | 784 | Untrained | Extra threshold | 14.86% | +1.08 |
| Remove the extra threshold | 784 | Untrained | Direct choice | 24.03% | +9.16 |
| Use the early calibration | 784 | Trained | Direct choice | 25.50% | +1.47 |

In the **direct choice**, the original timing must beat the reversed gaps. With the **extra threshold**, the original must also beat its own score at both -17 and +17 s. Under the extra threshold the trained score switched **13.48%** of the time against **14.86%** untrained. Changing rules thus moved the trained minus untrained gap by -2.85 points. The order of the steps matters. On this path the rule accounted for the largest change.

## Which decisions changed?

Each of the 784 pairs contributes once to this table. T is the trained projection, U the untrained consistency score. There were no ties.

| Direct choice on acceleration | U switched | U stayed | Total |
| --- | ---: | ---: | ---: |
| T switched | 53 | 138 | 191 |
| T stayed | 140 | 453 | 593 |
| Total | 193 | 591 | 784 |

The first examples of each disagreement in [plan order](plan.md) came from 106a. Rank counts from one on the complete unique list. Each entry gives the original and reversed scores. Compare scores only within a method.

| First rank | Method | Start 1, original vs reversed | Start 2, original vs reversed | Decision |
| ---: | --- | --- | --- | --- |
| 13700 | T | 0.338 vs 1.396 | 0.019 vs -0.232 | Loss to win |
| 13700 | U | 0.01583 vs 0.01729 | 0.01671 vs 0.02363 | Two losses |
| 15678 | T | 0.650 vs 1.319 | 0.543 vs 0.545 | Two losses |
| 15678 | U | 0.02144 vs 0.02770 | 0.02621 vs 0.01278 | Loss to win |

## The direction depended on the dates

The pooled counts give every pair the same weight. The planned comparison averages pairs within each tag, tags equally within a date and dates equally. The two positive dates were 12 and 13 May, with just 63 and 38 primary pairs. Giving dates equal weight puts the trained rate slightly higher even though its pooled count was lower. Joining those two dates leaves a gap of -0.13 points.

The [plan](plan.md#decision) required positive gaps on a strict majority of both dates and other wearers, and positive means after every single omission. **Both checks failed.** Similar overall frequencies do not establish equivalence.

| Group | T switches % | U switches % | T minus U, points | Random direction % |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 25.48 | 28.04 | -2.56 | 25.42 |
| 2014-04-24 | 22.26 | 22.43 | -0.16 | 29.51 |
| 2015-03-26 | 26.72 | 28.45 | -1.72 | 27.58 |
| 2015-04-07 | 19.10 | 20.22 | -1.12 | 23.51 |
| 2016-04-12 | 21.05 | 27.37 | -6.32 | 26.96 |
| 2016-05-12 | 34.92 | 20.63 | +14.29 | 27.47 |
| 2016-05-13 | 28.95 | 21.05 | +7.89 | 30.48 |
| ID 5720 | 30.77 | 32.05 | -1.28 | 29.53 |
| ID 5719 | 20.19 | 24.04 | -3.85 | 21.30 |
| ID 5987 | 27.46 | 21.90 | +5.56 | 28.88 |
| ID 5151 | 26.72 | 28.45 | -1.72 | 27.58 |
| ID 5759 | 19.10 | 20.22 | -1.12 | 23.51 |

For the other-wearer analysis we omitted the two wearers from 10 April 2015 (5979, 5981) on every date and unknown 103a. We combined both deployments of 5987. These 545 pairs share data with the date analysis. T switched at 24.85% vs 25.33% for U. The four photo agreements use 106a, 085a, 097a and 133a from [T-2858](../tag-names/names.txt). Signs count group sign assignments reaching the observed mean under exchangeability, a sensitivity check only.

| Grouping | Gap, points | Positive | Omit one, points | Signs |
| --- | ---: | ---: | ---: | ---: |
| Dates | +1.47 | 2/7 | -0.67 to +2.77 | 44/128 |
| Other wearers | -0.48 | 1/5 | -1.99 to +0.36 | 21/32 |
| May joined | -0.13 | 1/6 | -2.38 to +1.10 | 34/64 |
| Four photo agreements | +2.54 | 1/4 | -1.38 to +3.96 | 8/16 |

## What can calibration explain?

Both scores use the same mean vector v of normalized three-axis traces around 48 marks. T projects v onto a direction learned on earlier blocks from that tag. U measures its squared length. With original and reversed vectors x and r, T compares the sign of w dot (x - r). U uses the sign of (x + r) dot (x - r). The latter direction depends on the current alternatives.

For a uniformly random direction held fixed across starts, the expected switch rate was **27.28%** by date, above the trained 25.50%. For two nonzero difference vectors the fraction of directions giving opposite signs is their angle divided by pi. Rotating a line in their plane yields opposite signs in two sectors, each spanning that angle. A tie cannot switch. This is a geometric reference. It gives no error rate or causal estimate of training alone.

## Controls and counters

A is acceleration, M the magnetometer. R reverses each window around its own midpoint. F reverses all 49 marks once, taking the last 48 then the first 48. F preserves 47 reflected times but gives up matching each window's endpoints. The T minus U gap for direct choice was +1.47 points under R and +1.84 under F, a difference of -0.37 points. Both methods switched less under F. Greater stability does not tell us which decisions are correct.

Displaced comparisons move **both** alternatives by -17 or +17 s and average their results. These differ from imposing the extra threshold. T1, T2, U1 and U2 give the percentages of wins for the listed timing at each start. All rates below use equal date weights. Gaps are calculated before rounding.

| Sample | Sensor | Rule | T1 | T2 | U1 | U2 | T switch % | U switch % | Gap, points |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| primary | A | Direct R | 64.61 | 65.98 | 56.10 | 57.06 | 25.50 | 24.03 | +1.47 |
| primary | A | Direct F | 65.48 | 66.68 | 56.64 | 57.93 | 9.79 | 7.95 | +1.84 |
| primary | A | Extra R | 43.30 | 41.68 | 33.92 | 34.45 | 13.48 | 14.86 | -1.39 |
| primary | A | Extra F | 43.17 | 43.39 | 34.90 | 35.49 | 8.72 | 8.39 | +0.33 |
| primary | A | Displaced R | 49.71 | 48.44 | 47.86 | 48.42 | 27.30 | 25.32 | +1.99 |
| primary | A | Displaced F | 49.90 | 49.71 | 48.07 | 48.35 | 10.07 | 9.06 | +1.01 |
| primary | M | Direct R | 66.86 | 66.07 | 60.09 | 59.98 | 23.45 | 24.07 | -0.62 |
| primary | M | Direct F | 66.69 | 66.59 | 59.35 | 59.85 | 9.17 | 10.86 | -1.69 |
| primary | M | Extra R | 47.88 | 49.28 | 33.54 | 33.11 | 13.07 | 11.51 | +1.56 |
| primary | M | Extra F | 47.65 | 48.08 | 33.28 | 32.90 | 7.19 | 7.63 | -0.44 |
| primary | M | Displaced R | 50.29 | 51.40 | 52.39 | 50.18 | 29.98 | 27.05 | +2.93 |
| primary | M | Displaced F | 49.35 | 47.38 | 51.40 | 51.56 | 11.54 | 10.93 | +0.61 |
| wear | A | Direct R | 62.89 | 65.04 | 56.01 | 54.37 | 25.65 | 27.33 | -1.68 |
| wear | A | Direct F | 62.26 | 64.27 | 54.70 | 56.92 | 9.27 | 10.30 | -1.03 |
| wear | M | Direct R | 65.19 | 65.18 | 61.95 | 58.28 | 24.01 | 25.09 | -1.08 |
| wear | M | Direct F | 64.76 | 65.13 | 57.87 | 59.22 | 8.38 | 10.49 | -2.11 |
| broad | A | Direct R | 65.19 | 66.61 | 56.21 | 55.24 | 23.26 | 25.91 | -2.66 |
| broad | A | Direct F | 64.91 | 66.97 | 55.03 | 56.43 | 9.43 | 9.72 | -0.30 |
| broad | M | Direct R | 63.49 | 64.25 | 59.06 | 56.95 | 22.02 | 25.31 | -3.29 |
| broad | M | Direct F | 63.73 | 63.46 | 57.43 | 58.62 | 10.02 | 12.01 | -1.99 |

Raw counts on the 784 primary pairs follow. A gain means a loss became a win. Both, only T, only U and neither count **switches**, regardless of direction.

| Sensor | Rule | T gain | T loss | U gain | U loss | Both | Only T | Only U | Neither |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | Direct R | 97 | 94 | 100 | 93 | 53 | 138 | 140 | 453 |
| A | Direct F | 40 | 39 | 37 | 31 | 5 | 74 | 63 | 642 |
| A | Extra R | 41 | 59 | 56 | 50 | 16 | 84 | 90 | 594 |
| A | Extra F | 32 | 36 | 33 | 31 | 8 | 60 | 56 | 660 |
| M | Direct R | 102 | 104 | 97 | 102 | 59 | 147 | 140 | 438 |
| M | Direct F | 43 | 39 | 46 | 45 | 15 | 67 | 76 | 626 |
| M | Extra R | 57 | 44 | 41 | 41 | 9 | 92 | 73 | 610 |
| M | Extra F | 32 | 26 | 25 | 30 | 4 | 54 | 51 | 675 |

## Which recordings entered?

We replayed [the original order comparison](../click-imprint/order-plan.md) on 2,445 late blocks on nine dates. Calibration and test ranges remained disjoint including the shifts. A block was eligible only if the next mark on the full sorted unique list continued the regular stretch and the new window stayed inside the wear margin.

- **Broad** covers 2,426 blocks after excluding 19 without an eligible successor. Adjacent pairs can share a mark. T switched 515 times vs 591 for U, a gap of -2.66 points with equal dates.
- **Wear** keeps only the start of each stretch and removes 10 April 2015, leaving 940 pairs. This date supplied the original examples in #4621 and #4627.
- **Primary** excludes 156 pairs without clear position throughout both windows and controls. This removes all 20 on 115b, leaving seven dates. Every primary starting rank also occurs in the #4628 clear sample.

All dates have been examined before. [#4614](https://github.com/ivanbaluta/whales2human/blob/e687c56bdfbdd0a53b6b17712c6b5ced4b529ec3/experiments/rhythm-transfer/plan.md) used templates from other wearers for a different task. Here each template comes from the same tag's early data. A higher preference for the listed timing says nothing conclusive about the [source of a click](../../theories/current/click-maker.md#can-a-sensor-trace-check-the-names). Neighbours, reflections and movement of the mount remain possible. A useful next test would keep the same projection formula and compare matched calibration against a calibration learned with deliberately displaced times.

## Replay

From the repository root, use Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3. Keep the three input sources under an external directory `D`.

- [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) from Tiago A. Marques and the recording teams, `S429C/clall.txt` via f35af43. Use the [parent download commands](../click-imprint/README.md#inputs-and-commands).
- [S06 v2](../../SOURCES.md#s06-depth-and-posture) from Jacobs et al. in `S06`. Use all 12 files in the [plan](plan.md), including prh13 at 12.5 Hz for 134a with S429C alias sw16_134ad. Wear bounds and bout positions by @yesetsissenov are in the repository.
- [S19A](../../SOURCES.md#s19a-retagged-deployment) by Assayag, Gero, Paradise and Diamant, `S19A/dswp-2014-2016-retagged-maor-2025.csv` at aab40e2, deployment metadata only.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/score-pairs/test_compare.py
python3 -I experiments/score-pairs/compare.py "$D"
```

The [program](compare.py) checks both earlier inventories before comparison. The [untrained](../one-click-shift/check.py) and [trained](../trained-shift/replay.py) helpers are byte-identical to #4639 at the same paths so this check can run independently. Expect six tests, 195 and 126 switches on the #4628 replay, `primary 784` and `Primary supported False`. A separate implementation rebuilt the inputs and matched all 2,426 rank and selection records, all 174,672 scores within 1e-10, all decisions and the 784 primary projection controls.
