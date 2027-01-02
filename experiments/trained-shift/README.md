# The average preference held while individual decisions changed

T-2648 · [#4639](https://github.com/DenisSergeevitch/whales2human/pull/4639) · @ivanbaluta · 29 December 2026 · exploratory

**The original 65.26% reproduced.** On 2,426 of the 2,445 late blocks we could move the start by one click. On those same blocks the trained accelerometer comparison preferred the listed timing **65.19%** at the first start and **66.61%** at the next, weighting dates equally. Yet it changed its choice on 515 blocks. On 26 March 2015 the two rates were identical even though 24.18% of decisions changed.

The [plan](plan.md) asked whether the way we reverse the gaps contributes to these changes, and separately whether the [published preference](../../discoveries/click-imprint.md) survives on average. Both predictions held. The evidence for an effect specific to acceleration still falls short.

## Why the comparison can move

For each tag, [T-2648](../click-imprint/order-plan.md) learns a pattern from the early part of its recording. On a late block it asks which short sensor traces better match that pattern, those at the listed times or those at the times obtained by reversing the gaps. A win means the pattern preferred the listed times. This cannot establish who clicked.

We compared marks 1-48 with 2-49 using identical weights. The 47 shared marks retain their original times. What happens to their reflected times depends on the construction.

- **Separate reversals (R)** keep each window's endpoints. Changing the endpoints changes the reflection midpoint and can reposition all the interior marks.
- **Common reversal (F)** reverses all 49 marks once. Use the last 48 reflected times for start 1 and the first 48 for start 2. Now the same 47 reflected marks keep their times too. This shifts the first reversal forward by the final gap and the second back by the initial gap. Exact endpoint matching is lost.

The [untrained study, #4628](https://github.com/ivanbaluta/whales2human/blob/ff1b229aa15dea746b5fcf61a36240ed76bf629f/experiments/one-click-shift/README.md) used a different score and required the actual rhythm to beat both time shifts as well as reversal. Here we keep the trained rule. In each background comparison we move **both** rivals by -17 or +17 seconds. Those controls never decide an individual win. The two studies use different opportunities, so the size of the change between studies cannot isolate training.

## Primary test on other dates

As in #4628, take one pair from the beginning of each regular stretch outside 10 April 2015. Require a late first window and clear tag position. The acceleration decision changed in **25.50% vs 9.79%** of pairs with equal date weights. The gap was positive on all seven dates and for all five other identified wearers. Every omission of one date or one wearer gave a positive mean.

| Raw counts in 784 pairs | Separate | Common |
| --- | ---: | ---: |
| Listed timing won at start 1 | 506 | 504 |
| Listed timing won at start 2 | 509 | 505 |
| Loss became a win | 97 | 40 |
| Win became a loss | 94 | 39 |
| Any strict switch | 191 | 79 |

Both constructions switched on 37 pairs, separate alone on 154, common alone on 42, neither on 551. There were no ties. The pooled counts weight each pair equally. The rates below average within tag, then equally over tags in a group, then equally across groups. With equal dates the listed times won 64.61% and 65.98% with separate reversals, 65.48% and 66.68% with the common reversal.

The first examples of each direction were on 106a. At rank 13700 on the full sorted unique list, the original score went from 0.338 to 0.019 while the separate reversal fell from 1.396 to -0.232. The original won at the second start despite its score falling. At rank 13959 the original went from -0.402 to -0.384 while the separate reversal rose from -0.587 to 1.175. Here the original lost despite improving.

The other-wearer comparison uses 545 pairs. We removed both animals tagged on 10 April (5979 and 5981, also on 114a and 134a) and unknown 103a. We averaged 114b and 133a for ID 5987. These are overlapping views with calibration on each animal's own tag. We have no test of a single template transferred to other whales.

Start columns give percentages preferring the listed timing with R. Gain and loss are the two directions with R. The last three columns compare switch rates, with gaps in percentage points before rounding.

| Date or wearer | Start 1 | Start 2 | Gain | Loss | R switches | F switches | Gap |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 54.97 | 57.05 | 13.78 | 11.70 | 25.48 | 13.14 | +12.34 |
| 2014-04-24 | 73.63 | 71.55 | 10.09 | 12.17 | 22.26 | 8.35 | +13.92 |
| 2015-03-26 | 54.31 | 48.28 | 10.34 | 16.38 | 26.72 | 13.79 | +12.93 |
| 2015-04-07 | 68.54 | 74.16 | 12.36 | 6.74 | 19.10 | 8.99 | +10.11 |
| 2016-04-12 | 76.84 | 81.05 | 12.63 | 8.42 | 21.05 | 6.32 | +14.74 |
| 2016-05-12 | 55.56 | 58.73 | 19.05 | 15.87 | 34.92 | 4.76 | +30.16 |
| 2016-05-13 | 68.42 | 71.05 | 15.79 | 13.16 | 28.95 | 13.16 | +15.79 |
| ID 5720 | 55.13 | 60.26 | 17.95 | 12.82 | 30.77 | 12.82 | +17.95 |
| ID 5719 | 54.81 | 53.85 | 9.62 | 10.58 | 20.19 | 13.46 | +6.73 |
| ID 5987 | 64.62 | 68.84 | 15.84 | 11.62 | 27.46 | 5.54 | +21.92 |
| ID 5151 | 54.31 | 48.28 | 10.34 | 16.38 | 26.72 | 13.79 | +12.93 |
| ID 5759 | 68.54 | 74.16 | 12.36 | 6.74 | 19.10 | 8.99 | +10.11 |

## Broad check against the original result

First we replayed [the published output](../click-imprint/order.txt). On nine dates, acceleration (A) gave 1,610 wins in 2,445 late blocks, 1,193 and 1,232 under the shifts. Magnetometer (M) counts were 1,431, 1,246 and 1,209. All six date means matched within 1e-8.

Then we kept every late block with a qualifying next mark, including April 10 and uncertain positions. Nineteen had no eligible successor. The same 2,426 blocks enter both starts. With separate reversals, 272 losses became wins and 243 wins became losses. With the common reversal the corresponding counts were 120 and 100. Both changed on 114 pairs, separate alone on 401, common alone on 106 and neither on 1,805.

| Equal-date percentages | Original replay | Matched start 1 | Matched start 2 |
| --- | ---: | ---: | ---: |
| A prefers listed, R | 65.26 | 65.19 | 66.61 |
| A, both rivals -17 s | 49.37 | 49.25 | 49.28 |
| A, both rivals +17 s | 50.34 | 50.48 | 50.79 |
| M prefers listed, R | 63.51 | 63.49 | 64.25 |
| A prefers listed, F | - | 64.91 | 66.97 |

At each matched start A beat the average shifted comparison on eight of nine dates. Including every one-date omission, minimum credit was 63.53% and 65.34% respectively, and minimum leads over shifts were 13.89 and 14.92 points. Both starts met the parent thresholds (at least six dates, 55%, five points over shifts and positive leads on at least three quarters of dates). A exceeded M by **1.70 and 2.36 points**, below the separate five-point criterion for specificity. Starting later improved some dates and hurt others. There is no reason here to optimize the start by its score.

| Broad date | Start 1 | Start 2 | Gain | Loss | R switches | F switches |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 58.15 | 58.15 | 11.36 | 11.36 | 22.72 | 10.67 |
| 2014-04-24 | 68.57 | 69.59 | 10.82 | 9.81 | 20.62 | 9.27 |
| 2015-03-26 | 51.65 | 51.65 | 12.09 | 12.09 | 24.18 | 12.09 |
| 2015-04-07 | 69.71 | 69.71 | 11.06 | 11.06 | 22.12 | 10.10 |
| 2015-04-10 | 76.37 | 76.28 | 8.23 | 8.32 | 16.55 | 3.13 |
| 2016-04-12 | 78.45 | 76.80 | 8.84 | 10.50 | 19.34 | 7.18 |
| 2016-04-24 | 60.00 | 65.00 | 20.00 | 15.00 | 35.00 | 15.00 |
| 2016-05-12 | 59.85 | 63.87 | 14.23 | 10.22 | 24.45 | 8.39 |
| 2016-05-13 | 63.96 | 68.47 | 14.41 | 9.91 | 24.32 | 9.01 |

## What the controls say

The primary gap of 15.71 points also appeared on M (14.28 points). Even at shifted times A switched 27.30% vs 10.07%, a gap of 17.24 points before rounding. The change is compatible with how we construct the rival, including when the timing is deliberately displaced. Greater stability alone cannot establish higher accuracy. One magnetic counterexample is 134a, with the same switch rate for both constructions (2.63%).

The table reports switch rates in percent. Gap, omission range and background gap are in points. Positive counts groups with a strictly positive gap. Signs count assignments reaching the observed mean under exchangeability, a sensitivity calculation on reused groups. Background averages the two shifts. May joined groups 12-13 May 2016. Four photo matches use 106a, 085a, 097a and 133a with [T-2858 agreement](../tag-names/names.txt).

| Sensor | Grouping | R | F | Gap | Positive | Omit one | Signs | Background gap |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | Primary, dates | 25.50 | 9.79 | +15.71 | 7/7 | 13.30 to 16.65 | 1/128 | 17.24 |
| A | Primary, other wearers | 24.85 | 10.92 | +13.93 | 5/5 | 11.93 to 15.73 | 1/32 | 15.31 |
| A | May joined | 24.43 | 9.92 | +14.50 | 6/6 | 12.81 to 15.38 | 1/64 | 16.90 |
| A | Four photo matches | 27.88 | 10.09 | +17.79 | 4/4 | 13.66 to 20.35 | 1/16 | 17.51 |
| M | Primary, dates | 23.45 | 9.17 | +14.28 | 6/7 | 12.54 to 16.66 | 2/128 | 18.45 |
| M | Primary, other wearers | 26.72 | 11.15 | +15.57 | 5/5 | 13.28 to 17.86 | 1/32 | 15.84 |
| M | May joined | 25.16 | 9.69 | +15.47 | 6/6 | 13.62 to 17.14 | 1/64 | 18.12 |
| M | Four photo matches | 26.39 | 12.24 | +14.16 | 4/4 | 10.63 to 16.74 | 1/16 | 16.56 |
| A | All positions, dates | 25.65 | 9.27 | +16.38 | 8/8 | 14.94 to 17.19 | 1/256 | 16.39 |
| A | All positions, other wearers | 26.02 | 10.49 | +15.53 | 6/6 | 14.23 to 16.88 | 1/64 | 14.37 |
| M | All positions, dates | 24.01 | 8.38 | +15.62 | 8/8 | 13.57 to 17.64 | 1/256 | 18.17 |
| M | All positions, other wearers | 26.93 | 9.83 | +17.10 | 6/6 | 14.52 to 19.24 | 1/64 | 15.29 |
| A | Broad, dates | 23.26 | 9.43 | +13.83 | 9/9 | 13.06 to 14.14 | 1/512 | 13.15 |
| M | Broad, dates | 22.02 | 10.02 | +12.00 | 9/9 | 11.31 to 13.05 | 1/512 | 14.30 |

## Selection and limits

All blocks come from the [same recordings](../click-imprint/README.md#inputs-and-commands) as the order study. They overlap [#4268](../matched-search-rhythm/plan.md), the [within-sample audit](../within-sample/README.md) and parts of [#4614](https://github.com/ivanbaluta/whales2human/blob/e687c56bdfbdd0a53b6b17712c6b5ced4b529ec3/experiments/rhythm-transfer/plan.md). Early blocks ended more than 60 s before the wear midpoint. Late blocks started more than 60 s after it. We verified the training and test intervals stayed disjoint including the shifts. A long stretch can span the split in the broad analysis and neighboring pairs can share a mark.

Of the broad pairs, 940 started a regular stretch outside 10 April. The position check excluded 156, including all 20 on 115b. The [position labels](../behaviour-labels/README.md) are retrospective. An annotation gap can change where a stretch starts. All 12 tags had enough original calibration and test blocks.

| Tag | Late | No eligible next mark | Broad | First outside 10 April | Clear primary |
| --- | ---: | ---: | ---: | ---: | ---: |
| 106a | 147 | 0 | 147 | 78 | 78 |
| 106b | 298 | 2 | 296 | 125 | 104 |
| 114a | 290 | 3 | 287 | 106 | 106 |
| 114b | 264 | 1 | 263 | 108 | 95 |
| 085a | 274 | 1 | 273 | 140 | 116 |
| 097a | 214 | 6 | 208 | 117 | 89 |
| 100a | 56 | 0 | 56 | 0 | 0 |
| 100b | 292 | 2 | 290 | 0 | 0 |
| 103a | 182 | 1 | 181 | 95 | 95 |
| 115b | 40 | 0 | 40 | 20 | 0 |
| 133a | 277 | 3 | 274 | 83 | 63 |
| 134a | 111 | 0 | 111 | 68 | 38 |

This is an exploratory check of the ordering of marks on a recorder. Neighbours, echoes, calibration effects and mount motion remain possible. The [source question](../../theories/current/click-maker.md#can-a-sensor-trace-check-the-names) needs separate evidence. A useful next check would set the boundaries from independent annotations and test both constructions against known source labels on new encounters.

## Replay

From the repository root, use Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3. Keep the three input sources under an external directory `D`.

- [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) from Tiago A. Marques and the recording teams, `S429C/clall.txt` via f35af43. Use the [parent download commands](../click-imprint/README.md#inputs-and-commands).
- [S06 v2](../../SOURCES.md#s06-depth-and-posture) from Jacobs et al. in `S06`. Use all 12 files in the [plan](plan.md), including prh13 at 12.5 Hz for 134a with S429C alias sw16_134ad. Wear bounds and bout positions by @yesetsissenov are in the repository.
- [S19A](../../SOURCES.md#s19a-retagged-deployment) by Assayag, Gero, Paradise and Diamant, `S19A/dswp-2014-2016-retagged-maor-2025.csv` at aab40e2, deployment metadata only.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/click-imprint/order.py "$D/S429C/clall.txt" "$D/S06"
python3 -I experiments/trained-shift/test_replay.py
python3 -I experiments/trained-shift/replay.py "$D"
```

The [replay](replay.py) uses the original [training code](../click-imprint/score.py) and [order comparison](../click-imprint/order.py). The [selection helper](../one-click-shift/check.py) is included at the identical path and byte-identical to #4628 so either PR can run first. Expect seven tests, `primary 784`, `Primary supported True`, `wear 940` and `broad 2426`. Both starts print true for the order criteria and false for specificity.

Every paired first vote matched the original replay on both sensors and all three shifts. A separate implementation rebuilt the parent, selection, calibration and scores from the original files. It agreed on all 2,426 ranks, both selection flags, 87,336 projections within 1e-10 and all 58,224 votes.
