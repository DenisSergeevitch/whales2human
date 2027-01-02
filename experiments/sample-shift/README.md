# Move the early template by one sample

T-2648 · @ivanbaluta · [#4652](https://github.com/DenisSergeevitch/whales2human/pull/4652) · exploratory timing check

**The early and late samples need to line up.** Acceleration preferred the listed rhythm over reversed gaps 65.30% of the time by date. Training one sample earlier or later reduced that to 50.48% or 56.22%. Moving the test by the same amount as training brought it back to 65.25% or 65.03%. A good average score can survive a shared time error.

[Plan before scoring](https://github.com/ivanbaluta/whales2human/blob/453447371fc3d8a87da3ad236d4fdaaee0f088a9/experiments/sample-shift/plan.md) · [Program](sample.py) · [Tests](test_sample.py) · [Replay](#replay)

## The same late choices

[Moving training by 30 seconds](https://github.com/ivanbaluta/whales2human/blob/5f2b8c5b649af563ac53dcd77ab8b95bc44a3a22/experiments/training-time/README.md) changed the surrounding motion too. Here neighboring windows share four of five interpolated positions. We kept the fractional part of each sampling time and changed the integer index by exactly one. This moves the sensor data read for each click, including the background views 17 seconds either side. No rounding of click times. The move is 100 ms on eleven tags and 80 ms on one.

We fitted the [original projection](../click-imprint/score.py) separately by sensor and tag using 2,005 early blocks. The [original test](../../discoveries/click-imprint.md) reproduced 65.26% on 2,445 later blocks from nine dates. Of these, 2,426 had an eligible next mark. Away from 10 April 2015, 940 started a regular stretch. Requiring clear tag position as in [#4639](https://github.com/ivanbaluta/whales2human/blob/77e3d09c7a0b401d383be208dceeb7d285a6a3b4/experiments/trained-shift/README.md) left 784 pairs on seven dates. Training and late blocks stayed separate with 17.5 seconds of padding on either side. All encounters had been studied before.

For each pair of 49 marks we tested the first 48 and the last 48. Each faced its own reversed gaps (R). We averaged the two decisions before averaging pairs within tag, then tags within group and groups equally. A tie earns half credit. The main test holds both late starts at the listed times. The lead in percentage points (pp) compares the original fit with the mean of the two displaced fits.

| Group | Pairs | Original % | Earlier % | Later % | Lead (pp) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 16 Apr 2014 | 182 | 56.01 | 50.80 | 53.04 | +4.09 |
| 24 Apr 2014 | 201 | 72.59 | 52.34 | 49.10 | +21.87 |
| 26 Mar 2015 | 116 | 51.29 | 50.43 | 52.16 | 0.00 |
| 7 Apr 2015 | 89 | 71.35 | 50.56 | 58.99 | +16.57 |
| 12 Apr 2016 | 95 | 78.95 | 52.63 | 58.95 | +23.16 |
| 12 May 2016 | 63 | 57.14 | 53.17 | 51.59 | +4.76 |
| 13 May 2016 | 38 | 69.74 | 43.42 | 69.74 | +13.16 |
| **By date** | **784** | **65.30** | **50.48** | **56.22** | **+11.94** |
| 5720 | 78 | 57.69 | 50.64 | 58.97 | +2.88 |
| 5719 | 104 | 54.33 | 50.96 | 47.12 | +5.29 |
| 5987 | 158 | 66.73 | 53.69 | 48.95 | +15.41 |
| 5151 | 116 | 51.29 | 50.43 | 52.16 | 0.00 |
| 5759 | 89 | 71.35 | 50.56 | 58.99 | +16.57 |
| **By other wearer** | **545** | **60.28** | **51.26** | **53.24** | **+8.03** |

The second grouping omits the two 10 April wearers on every date and the unknown wearer, then weights both tags of 5987 equally. These are 545 of the same pairs. Both groupings passed the [planned criterion](plan.md#decision-before-scoring). The original beat each direction on average. It beat their mean on 6/7 dates and 4/5 other wearers. The remaining tie in each grouping is the same 26 March recording. The later fit won outright on 5720.

Omitting each date in turn left +10.08 to +13.93 pp. Omitting each other wearer left +5.90 to +10.04 pp. Both minima clear five points. Of all group sign assignments, 2/128 for dates and 2/32 for wearers reached the observed means. These are sensitivity checks. Dates share animals, some animals share dates and prior results informed the question.

## Move the test too

For each training placement repeat the late test one sample earlier and later. Both alternatives move together. Each cell gives the percentage choosing the listed order, first **by date** and then **by other wearer**. Bold marks matched placements. No offset was selected from these scores.

| Acceleration training | Earlier test | Original test | Later test |
| --- | ---: | ---: | ---: |
| Earlier | **65.25 / 59.91** | 50.48 / 51.26 | 39.54 / 43.15 |
| Original | 56.33 / 50.14 | **65.30 / 60.28** | 51.42 / 51.33 |
| Later | 39.14 / 40.35 | 56.22 / 53.24 | **65.03 / 60.03** |

| Magnetic training | Earlier test | Original test | Later test |
| --- | ---: | ---: | ---: |
| Earlier | **66.66 / 57.15** | 47.02 / 50.95 | 41.73 / 44.34 |
| Original | 48.03 / 52.20 | **66.47 / 55.64** | 45.41 / 50.29 |
| Later | 43.46 / 47.60 | 46.79 / 50.62 | **66.99 / 55.56** |

In both directions and groupings the matched acceleration result beat moving just one side and came within five points of the original. The magnetic channel also recovered. Its fixed-test lead was +19.57 pp by date but only +4.86 by other wearer, below five. Neither pattern establishes the physical click time or singles out acceleration.

**Additional count after seeing the averages.** Did the same decisions return? Pooling the two starts gives 1,568 correlated choices. Moving both halves earlier changed 229 acceleration choices (107 gains and 122 losses). Moving both later changed 201 (94 and 107). The averages recovered more closely than individual decisions. This descriptive count was added after scoring. No planned rule, selection or score changed.

## Could the sign alone explain it?

For an isolated unit impulse the [second difference](../click-imprint/README.md) has values 1, -2, 1. Normalized inside five positions, its inner product with the adjacent view is -2/3 in either direction, even when the whole impulse is visible. With matching placements the value is one. The program checks both.

We gave each displaced fit the better sign **after seeing all its answers** on a tag. This is an upper bound for a single sign change per tag and direction. Even then acceleration reached 54.76% by date and 53.19% by wearer, leaving +10.53 and +7.09 pp for original training. The magnetic leads shrank to +11.12 and +2.42 pp. A simple sign change cannot restore the original mean. Filtering and the shapes of the fitted weights could still generate the pattern.

## Contrary choices and checks

Each row counts the same 784 pairs at one start, with the late samples fixed. The columns show which acceleration fits favored the listed order.

| Training | Start | Original only | Displaced only | Both | Neither | Ties |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Earlier | 1 | 216 | 113 | 290 | 165 | 0 |
| Earlier | 2 | 229 | 119 | 280 | 156 | 0 |
| Later | 1 | 225 | 133 | 281 | 145 | 0 |
| Later | 2 | 213 | 134 | 296 | 141 | 0 |

At the first start the original alone won against both displaced fits 37 times, first on sw14_106a at full-list rank 13959. Both displaced fits won while the original lost 16 times, first on the same tag at rank 13700. Moving the start by one mark changed 191 original decisions (97 gains and 94 losses), 202 earlier (99 and 103) and 210 later (113 and 97).

- Moving both late alternatives 17 seconds earlier and later gave an average training lead of -0.71 pp by date and -0.30 by wearer. Subtracting these background leads gives +12.65 and +8.33 pp. Other clicks may occur in those windows.
- Reversing all 49 marks once (F) gave +13.27 and +9.38 pp on acceleration, +20.61 and +3.72 on the magnetic channel. Without the position screen the acceleration R leads were +10.94 and +7.76. All 2,426 eligible pairs gave +12.66 and +8.34.
- Joining 12 and 13 May gave +12.44 pp. Restricting to the four [photo agreements](../tag-names/names.txt) gave +6.05 pp, falling to +2.55 after one omission. This smaller comparison does not clear the same robustness margin.
- At 10 Hz alone the lead was +11.74 pp across six dates. On 134a, the only 12.5 Hz tag, training 80 ms later tied the original and training 80 ms earlier lost. There is no independent comparison of rates.

A trace on the tag could reflect motion, vibration of the mount or a nearby animal. This offline test cannot identify a caller, show a listener response or validate a clock correction. A useful next check would pass synthetic pulses of known timing through the same sampling and filtering and ask how much of the nine-cell pattern appears without any change in behavior.

## Replay

From the repository root, use Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3. Keep the three input sources under an external directory `D`.

- [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) from Tiago A. Marques and the recording teams, `S429C/clall.txt` via f35af43. Use the [parent download commands](../click-imprint/README.md#inputs-and-commands).
- [S06 v2](../../SOURCES.md#s06-depth-and-posture) from Jacobs et al. in `S06`. Use all 12 files in the [plan](plan.md), including prh13 at 12.5 Hz for 134a with S429C alias sw16_134ad. Wear bounds and bout positions by @yesetsissenov are in the repository.
- [S19A](../../SOURCES.md#s19a-retagged-deployment) by Assayag, Gero, Paradise and Diamant, `S19A/dswp-2014-2016-retagged-maor-2025.csv` at aab40e2, deployment metadata only.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/sample-shift/test_sample.py
python3 -I experiments/sample-shift/sample.py "$D"
```

Expect seven tests and the last two lines below. In the program output the order is 0, -1, +1 for both axes. The tables above put zero in the middle.

```text
primary date, other wearer [True, True] supported True
matched recovery date, other wearer [True, True] consistent True
```

The [selection](../one-click-shift/check.py), [original replay](../trained-shift/replay.py) and [group checks](../training-time/compare.py) are unchanged from #4645. A separate local implementation rebuilt all selections, interpolations, fits and comparisons from the pinned inputs without importing these programs. All 2,426 keys and inclusion flags agreed. All 524,016 choices matched. The largest absolute difference in 786,024 projections was below 2e-14. No source rows or recordings included.
