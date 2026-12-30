# One click can change the answer by moving the comparison

T-2648 · [#4628](https://github.com/DenisSergeevitch/whales2human/pull/4628) · @ivanbaluta · 29 December 2026 · exploratory

Move a 48-click window by one mark. **The acceleration check changed its decision 13.79% of the time with the usual reversal and 8.59% with one shared reversal**, weighting seven dates equally. The difference held on every eligible date and for all five other identified wearers. The second start gained 98 passes and lost 97. There is no consistent advantage to starting later.

## What moved?

On 10 April 2015, two trains of [55](https://github.com/ivanbaluta/whales2human/blob/2ce9809d43433dd3df0179f4895840738097c457/experiments/shared-run/README.md) and [52](https://github.com/ivanbaluta/whales2human/blob/989804d58281fafdbf97d968b425cbf9dbabca11/experiments/second-run/README.md) marks both lost to a reversed rhythm at the first start and passed at the second. We excluded that entire day. The [plan](plan.md) tests the tag-clock part of the comparison on other recordings off Dominica. Here the stretches come from the tag's own list. There is no requirement for matching boat times.

Take the first 49 marks of a regular stretch. At marks 1-48 and again at 2-49, measure how much the short acceleration traces resemble each other. The original score must strictly beat the scores at -17 s, +17 s and at times with the gaps in reverse order. We used the same untrained score throughout.

- **Separate reversals** keep the endpoints of each window. Moving the start changes the midpoint of reflection. Even the 47 marks present in both windows can move to new times in the reversed list.
- **Common reversal** reflects all 49 once. The first window uses the last 48 reflected times, the second uses the first 48. The 47 shared marks now retain their reflected times. Original and shifted scores stay identical between methods.

This trades one property for another. The common comparison translates the first reversal forward by the last gap and the second backward by the first gap. It gives up exact endpoint matching. Fewer changes establish greater stability under this construction. They cannot tell us which decisions are correct.

## Both directions occurred

The first start passed 475 times and the second 476 times in 1,466 pairs with clear tag position. These are raw counts. The corresponding means with equal date weights were 33.37% and 33.29%. Gains and losses averaged 6.86% and 6.93%. Specifically, **68** pairs repeated the April change from losing to reversal to passing, while **60** passed first and then lost to reversal. The remaining changes fell outside these stricter definitions.

| Did the pass decision change? | Common changed | Common stayed | Total |
| --- | ---: | ---: | ---: |
| Separate changed | 93 | 102 | 195 |
| Separate stayed | 33 | 1,238 | 1,271 |
| Total | 126 | 1,340 | 1,466 |

The 33 changes unique to the common comparison are counterexamples to any guarantee of stability. Across **all** pairs with equal date weights, the mean absolute change in score was 0.00225 for the actual marks, 0.00794 for separate reversals and 0.00205 for the common reversal. This includes unchanged decisions.

The first examples of each direction in [plan order](plan.md) both come from 106a. Rank counts from one on its full sorted unique list. Both shifts scored below the original at both starts in these examples.

| First rank | Original, starts 1 to 2 | Separate reversal | Common reversal | Separate decision |
| ---: | --- | --- | --- | --- |
| 6397 | 0.03536 to 0.03556 | 0.02983 to 0.03826 | 0.03797 to 0.03148 | pass to miss |
| 10646 | 0.02695 to 0.02742 | 0.02768 to 0.01683 | 0.02193 to 0.02043 | miss to pass |

## Dates and other wearers

Average pairs within tag, then tags within group, then groups equally. The date analysis includes all eligible deployments. The wearer analysis removes both animals tagged on 10 April (5979 also on 114a and 5981 also on 134a) and unknown 103a. It covers 1,005 pairs on six deployments of five other wearers. ID 5987 appears on 114b and 133a and receives one vote. The two groupings reuse observations.

Gain and loss refer to separate reversals. Rates are percentages. The last column subtracts common from separate in percentage points before rounding.

| Date or wearer | Gain | Loss | Separate changes | Common changes | Difference |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 7.84 | 6.08 | 13.92 | 8.99 | +4.93 |
| 2014-04-24 | 4.42 | 6.00 | 10.42 | 7.65 | +2.77 |
| 2015-03-26 | 7.79 | 5.84 | 13.64 | 8.44 | +5.19 |
| 2015-04-07 | 6.19 | 7.22 | 13.40 | 7.22 | +6.19 |
| 2016-04-12 | 6.57 | 6.10 | 12.68 | 9.39 | +3.29 |
| 2016-05-12 | 8.18 | 6.29 | 14.47 | 9.43 | +5.03 |
| 2016-05-13 | 7.00 | 11.00 | 18.00 | 9.00 | +9.00 |
| ID 5720 | 7.75 | 4.23 | 11.97 | 6.34 | +5.63 |
| ID 5719 | 7.94 | 7.94 | 15.87 | 11.64 | +4.23 |
| ID 5987 | 6.48 | 6.44 | 12.92 | 8.31 | +4.61 |
| ID 5151 | 7.79 | 5.84 | 13.64 | 8.44 | +5.19 |
| ID 5759 | 6.19 | 7.22 | 13.40 | 7.22 | +6.19 |

## What could explain it?

The [planned criterion](plan.md#decision-and-checks) held. Both groupings exceeded the minimum size and a strict majority was positive. Omitting any single date or wearer left a positive gap. **The magnetometer showed much the same effect** at +5.08 points across dates. That fits a general sensitivity of the comparison. A shared oscillation, movement of the mount or other clicks could give similar traces. No claim of an acceleration signature unique to a caller follows.

A denotes acceleration and M the magnetometer. The primary rows use clear positions. All wear includes unknown positions. May joined groups 12 and 13 May 2016 together. Four photo matches restrict to 106a, 085a, 097a and 133a where the [T-2858 photo assignment](../tag-names/names.txt) agrees with S19A. Omission ranges are in points. Signs count assignments of signs to group differences giving at least the observed mean under exchangeability. These are descriptive checks on a small, reused sample.

| Comparison | Separate % | Common % | Gap, points | Positive | Omit one | Signs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A, dates | 13.79 | 8.59 | +5.20 | 7/7 | 4.57 to 5.61 | 1/128 |
| A, other wearers | 13.56 | 8.39 | +5.17 | 5/5 | 4.92 to 5.41 | 1/32 |
| A, May joined | 13.38 | 8.48 | +4.90 | 6/6 | 4.47 to 5.32 | 1/64 |
| A, four photo matches | 13.37 | 7.86 | +5.51 | 4/4 | 5.29 to 5.67 | 1/16 |
| A, all wear, dates | 14.57 | 8.53 | +6.04 | 8/8 | 5.32 to 6.43 | 1/256 |
| A, all wear, other wearers | 14.91 | 8.47 | +6.44 | 6/6 | 5.50 to 6.87 | 1/64 |
| A, all wear, May joined | 14.43 | 8.43 | +6.00 | 7/7 | 5.14 to 6.45 | 1/128 |
| A, all wear, four photo matches | 13.92 | 8.10 | +5.82 | 4/4 | 5.21 to 6.10 | 1/16 |
| M, dates | 12.79 | 7.71 | +5.08 | 7/7 | 4.28 to 5.71 | 1/128 |
| M, other wearers | 10.97 | 7.27 | +3.70 | 5/5 | 2.44 to 4.30 | 1/32 |
| M, May joined | 12.45 | 7.34 | +5.11 | 6/6 | 4.16 to 5.87 | 1/64 |
| M, four photo matches | 12.87 | 8.88 | +3.99 | 4/4 | 2.39 to 4.88 | 1/16 |
| M, all wear, dates | 11.30 | 8.07 | +3.23 | 7/8 | 2.28 to 5.27 | 24/256 |
| M, all wear, other wearers | 9.64 | 7.88 | +1.76 | 5/6 | 0.40 to 4.34 | 17/64 |
| M, all wear, May joined | 10.85 | 7.84 | +3.01 | 6/7 | 1.87 to 5.36 | 18/128 |
| M, all wear, four photo matches | 13.26 | 8.76 | +4.50 | 4/4 | 3.15 to 5.44 | 1/16 |

## Inclusion and prior use

From 228,845 unique marks across ten lists we recovered 2,259 maximal stretches with gaps from 0.25 through 1.5 s. We discarded 505 under 49 marks and five whose first pair crossed the 48 s wear margin. Of 1,749 remaining pairs, 283 lacked clear position throughout the padded interval. All 36 on 115b had unknown position, leaving seven of eight dates. Each stretch contributes at most one pair. A missing or extra mark can change the start. The screen uses retrospective information.

The last six columns are acceleration counts for clear positions. R gain and R loss are the stricter transitions involving a direct loss to reversal. Dashes indicate no eligible pair.

| Tag | Short | Wear loss | Position loss | Clear | Gain | Loss | R gain | R loss | Separate | Common |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 106a | 28 | 0 | 39 | 142 | 11 | 6 | 8 | 4 | 17 | 9 |
| 106b | 67 | 1 | 21 | 189 | 15 | 15 | 10 | 8 | 30 | 22 |
| 114a | 26 | 0 | 28 | 148 | 6 | 8 | 3 | 3 | 14 | 12 |
| 114b | 73 | 1 | 57 | 167 | 8 | 11 | 6 | 9 | 19 | 12 |
| 085a | 75 | 0 | 24 | 154 | 12 | 9 | 9 | 7 | 21 | 13 |
| 097a | 60 | 1 | 28 | 194 | 12 | 14 | 10 | 8 | 26 | 14 |
| 103a | 62 | 0 | 0 | 213 | 14 | 13 | 9 | 7 | 27 | 20 |
| 115b | 9 | 1 | 36 | 0 | - | - | - | - | - | - |
| 133a | 41 | 0 | 20 | 159 | 13 | 10 | 8 | 6 | 23 | 15 |
| 134a | 64 | 1 | 30 | 100 | 7 | 11 | 5 | 8 | 18 | 9 |

These dates have already contributed to [T-2648](../../discoveries/click-imprint.md) and [#4268](../matched-search-rhythm/plan.md). Some wearers and dates also entered [#4614](https://github.com/ivanbaluta/whales2human/blob/e687c56bdfbdd0a53b6b17712c6b5ced4b529ec3/experiments/rhythm-transfer/plan.md). This check uses no training and compares neighboring windows at the beginning of stretches. It does not retest the trained preference over nonoverlapping blocks. The metadata identify likely wearers. The [source question](../../theories/current/click-maker.md#can-a-sensor-trace-check-the-names) remains open. For a stronger test, fix starts independently of these scores and compare both rules against independently localized clicks on new encounters.

## Replay

Use Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3 from the repository root. Keep the inputs under an external directory `D`.

- [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) from Tiago A. Marques and the recording teams, `S429C/clall.txt` via f35af43. Use the [T-2648 input instructions](../click-imprint/README.md#inputs-and-commands).
- [S06 v2](../../SOURCES.md#s06-depth-and-posture) from Jacobs et al., `S06/swYY_DDDxprh10.mat` for the listed tags except `S06/sw16_134aprh13.mat`. The latter uses 12.5 Hz and the S429C list ending in 134ad. [Wear bounds](../behaviour-labels/deployments.csv) and [position labels](../behaviour-labels/bouts.csv) by @yesetsissenov are in the repository.
- [S19A](../../SOURCES.md#s19a-retagged-deployment) from Assayag, Gero, Paradise and Diamant, `S19A/dswp-2014-2016-retagged-maor-2025.csv` at aab40e2. Only deployment metadata are used. The four-tag sensitivity uses published photo assignments, with no new photo fitting.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/one-click-shift/test_check.py
python3 -I experiments/one-click-shift/check.py "$D"
```

Expect seven tests, `A clear 1466`, `Primary prediction supported True` and `A all wear 1749`. The [program](check.py) also prints the parent block inventories from [order.record](../click-imprint/order.py) for reference. The paired analysis starts from the full original lists. A second implementation read the inputs independently. It matched the starting ranks, position flags and decisions for all 1,749 pairs. All 34,980 scores agreed within 1e-12.
