# Does calibration need the original click times?

T-2648 · @ivanbaluta · [#4645](https://github.com/DenisSergeevitch/whales2human/pull/4645) · exploratory measurement check

**Yes for these two 30-second displacements.** When acceleration was calibrated at the listed click times, it preferred the listed rhythm to its reversal 65.30% of the time by date. Training 30 seconds earlier gave 52.13% and training 30 seconds later gave 52.90%. Each fit saw exactly the same later choices. The magnetic channel showed an even larger advantage. The source of the trace remains open.

[Plan before scoring](https://github.com/ivanbaluta/whales2human/blob/814e53e3c9aec31ad4f5cf592afe98ddde1643b3/experiments/training-time/plan.md) · [Method](compare.py) · [Tests](test_compare.py) · [Replay](#replay)

## What changed

[The previous comparison](https://github.com/ivanbaluta/whales2human/blob/247fcd0d0e8c35b92c04d4815fdbb795b0b83b7f/experiments/score-pairs/README.md) changed the formula along with training. Here we use the same [T-2648 projection](../click-imprint/score.py) every time. The [location scan](../click-imprint/locate-plan.md) moved both halves of each record. In this comparison only the training marks move. No offset search.

- On each of 12 tags fit separate acceleration (A) and magnetic (M) weights on earlier trains. Use the same 2,005 blocks of 48 marks in all fits. For each block subtract its two background views at -17 and +17 seconds, averaged, before computing the mean and regularized covariance. Move all three views together. At a training shift of 30 seconds the nearest of these views is 13 seconds from the mark's own time. A 17-second shift would subtract the original view.
- Replay the [parent](../../discoveries/click-imprint.md) on 2,445 late blocks from nine dates. It gives 65.26% for A, weighted equally by date. In [#4639](https://github.com/ivanbaluta/whales2human/blob/77e3d09c7a0b401d383be208dceeb7d285a6a3b4/experiments/trained-shift/README.md), 2,426 blocks had an eligible next mark. Outside 10 April 2015, 940 pairs start a regular stretch. Requiring clear tag position over both windows and background views leaves 784 pairs on seven dates. All training and test intervals stay apart with 47.4 and 17.4 seconds of padding respectively.
- In each pair compare marks 1-48 and then 2-49 against their own reversed gaps (R). Give the listed rhythm one point for a higher score and half for a tie. Average the two starts and then average the two control fits **after** making each choice. Weight pairs equally within tag, tags equally within date and dates equally. The lead is the original percentage minus the mean control percentage in percentage points (pp).
- Separately group by wearer, dropping both 10 April wearers on every date and the unidentified tag. Combine the two deployments of 5987 with equal weights. That leaves 545 of the same pairs on five wearers. All comparisons are offline after both windows and controls. No new encounters.

## Which groups carried the result?

| Group | Pairs | Original % | -30 s % | +30 s % | Lead (pp) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 16 Apr 2014 | 182 | 56.01 | 53.53 | 50.32 | +4.09 |
| 24 Apr 2014 | 201 | 72.59 | 49.82 | 54.76 | +20.30 |
| 26 Mar 2015 | 116 | 51.29 | 46.12 | 48.28 | +4.09 |
| 7 Apr 2015 | 89 | 71.35 | 57.30 | 51.69 | +16.85 |
| 12 Apr 2016 | 95 | 78.95 | 58.42 | 57.89 | +20.79 |
| 12 May 2016 | 63 | 57.14 | 52.38 | 46.83 | +7.54 |
| 13 May 2016 | 38 | 69.74 | 47.37 | 60.53 | +15.79 |
| **By date** | **784** | **65.30** | **52.13** | **52.90** | **+12.78** |
| 5720 | 78 | 57.69 | 51.28 | 50.64 | +6.73 |
| 5719 | 104 | 54.33 | 55.77 | 50.00 | +1.44 |
| 5987 | 158 | 66.73 | 51.72 | 53.41 | +14.16 |
| 5151 | 116 | 51.29 | 46.12 | 48.28 | +4.09 |
| 5759 | 89 | 71.35 | 57.30 | 51.69 | +16.85 |
| **By other wearer** | **545** | **60.28** | **52.44** | **50.80** | **+8.66** |

Both groupings passed the [planned rule](plan.md#decision-before-scoring). The original beat each control on average. It beat their mean on 7/7 dates and 5/5 wearers. Dropping any one group left +11.44 to +14.23 pp by date and +6.61 to +10.46 pp by wearer, above the five-point margin. For wearer 5719 the earlier control did beat the original individually.

**How precisely is the gain known?** We reproduced the descriptive 95% intervals in [the recount by @YevgeniyMovsesov](https://github.com/DenisSergeevitch/whales2human/pull/4645#pullrequestreview-6544712907). The lead over the mean of the two 30 s controls spans +5.97 to +19.58 pp across seven dates (784 pairs) and +0.47 to +16.85 pp across five wearers (545 pairs). For wearers the interval includes gains below five points, even though the mean and every omission cleared that threshold.

Use the individual `lead` values printed under `date` and `other` for `primary 784 A R` before rounding to the table precision. Take their mean plus or minus the 97.5th percentile of Student's t with n - 1 degrees of freedom times their sample standard deviation divided by sqrt(n). This post hoc check treats groups within each summary as independent. It leaves the planned decision unchanged.

Only 1/128 date and 1/32 wearer sign assignments reached the observed means. These fractions describe sensitivity to assigning signs. Dates share wearers, some wearers share dates, and the two analyses overlap. They do not give independent replications or account for previous searches. Joining 12 and 13 May gave +12.96 pp on six groups (omissions +11.40 to +14.74). The four [photo agreements](../tag-names/names.txt) gave +8.80 pp (omissions +6.12 to +10.37).

## What else can explain it?

Shift both late alternatives together by 17 seconds in each direction, then average their credits. The lead largely disappears. Reversing all 49 marks once and taking the matching 48 at each start (F) preserves the advantage at listed times. The table shows leads in pp for each comparison. The last column subtracts the date background from the date result.

| Sample and sensor | Dates | Date background | Other wearers | Wearer background | Date difference |
| --- | ---: | ---: | ---: | ---: | ---: |
| 784 A, R | +12.78 | -1.06 | +8.66 | -1.20 | +13.84 |
| 784 A, F | +13.65 | +0.85 | +9.36 | +1.63 | +12.79 |
| 784 M, R | +19.13 | -0.24 | +9.88 | -0.61 | +19.37 |
| 784 M, F | +18.06 | -2.66 | +8.84 | -0.77 | +20.72 |
| 940 A, R without position screen | +12.46 | -0.06 | +9.16 | -0.85 | +12.52 |
| 2,426 A, R all eligible pairs | +14.35 | -0.52 | +9.89 | -1.99 | +14.87 |

For A, R the original and control mean on displaced late marks gave 49.07% and 50.13% by date. For M, R at listed times they gave 66.47% and 47.34%. The large magnetic contrast includes relatively weak control fits. It gives no basis for assigning the effect specifically to acceleration. The code prints both reversals and both sensors for all three samples.

**The training controls contain other marks.** Of 96,240 displaced centers, 33,843 at -30 seconds and 33,671 at +30 were within one native sample of a mark in the full list (35.17% and 34.99%). We retained them all. These controls preserve sample phase, but the motion, other clicks and recording conditions can change over 30 seconds. The comparison does not measure timing precision. A tag disturbance, a nearby animal or a shared movement could contribute. It cannot identify who clicked, who heard it or what it meant.

## Disagreements and counterexamples

Each row below counts 784 choices, pooled without date weighting. Columns refer to which fits preferred the listed rhythm.

| Start | Control | Original only | Control only | Both | Neither | Tie |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 1 | -30 s | 212 | 130 | 294 | 148 | 0 |
| 1 | +30 s | 236 | 154 | 270 | 124 | 0 |
| 2 | -30 s | 222 | 107 | 287 | 168 | 0 |
| 2 | +30 s | 260 | 148 | 249 | 127 | 0 |

At start 1 the original alone preferred the listed rhythm in 93 pairs, first on sw14_106a at full-list rank 15935. Both controls preferred it while the original lost in 66 pairs, first on the same tag at rank 15002. Ranks start at one.

Moving from start 1 to 2 changed 191 original choices (97 gains, 94 losses), 226 for -30 seconds (98, 128) and 211 for +30 (92, 119). The respective switch rates by date were 25.50%, 29.06% and 27.92%. Even the aligned fit changed its choice about a quarter of the time. A higher average win rate offers little assurance for one window.

A narrower follow-up would displace only the training marks by one native sample in each direction, preserving the test and sample phase. It would ask how local the alignment advantage is before interpreting the difference over 30 seconds.

## Replay

From the repository root, use Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3. Keep the three input sources under an external directory `D`.

- [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) from Tiago A. Marques and the recording teams, `S429C/clall.txt` via f35af43. Use the [parent download commands](../click-imprint/README.md#inputs-and-commands).
- [S06 v2](../../SOURCES.md#s06-depth-and-posture) from Jacobs et al. in `S06`. Use all 12 files in the [plan](plan.md), including prh13 at 12.5 Hz for 134a with S429C alias sw16_134ad. Wear bounds and bout positions by @yesetsissenov are in the repository.
- [S19A](../../SOURCES.md#s19a-retagged-deployment) by Assayag, Gero, Paradise and Diamant, `S19A/dswp-2014-2016-retagged-maor-2025.csv` at aab40e2, deployment metadata only.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/training-time/test_compare.py
python3 -I experiments/training-time/compare.py "$D"
```

Expect six tests, `training tags, marks, nearby at -30, +30 12 96240 33843 33671` and `primary date, other wearer [True, True] supported True`. The [pair selection](../one-click-shift/check.py) and [original replay](../trained-shift/replay.py) are unchanged from #4639. No raw data included.

A separate local implementation read the pinned files and rebuilt the splits, fits, interpolations and choices without calling the project scorers. All 2,426 keys and inclusion flags agreed. The largest absolute difference across 262,008 projections was below 1e-14. All 174,672 choices matched, including background and reversal checks. All samples during wear were finite. The nonfinite acceleration values in 115b and 134a occur after wear, outside every input window. No exclusions or decision rules changed after scoring.
