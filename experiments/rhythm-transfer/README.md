# Does click timing transfer to a different whale's tag?

[T-2648](../../discoveries/click-imprint.md) · @ivanbaluta ·
[#4614](https://github.com/DenisSergeevitch/whales2human/pull/4614)
· 29 December 2026
· [Plan before scoring](https://github.com/ivanbaluta/whales2human/blob/ee886a90152c276de3c77bc544602eb643487322/experiments/rhythm-transfer/plan.md)
· [Code](transfer.py) · [Tests](test_method.py)

**Training on other wearers gave little advantage over a rule with
no training.** A fixed pattern picked which tag listed a search train
60.01% of the time. A simple measure of how consistently the sensor
moved at click times gave 59.02%. The planned minimum gain was two
percentage points. For recognizing the rhythm itself, the simpler
rule did better.

The target is a recording list. We have no independent evidence here
about which animal produced a click. See the [caller question](../../theories/current/click-maker.md#can-a-sensor-trace-check-the-names).

## Two decisions on the same trains

We learned one pattern from 1,378 early blocks on eight tags worn
by six named whales on five dates off Dominica. We froze it before
using the eight test tags on four other dates. The two sets shared
no recorded wearer or date. The recordings themselves have been
studied before. This is an exploratory reanalysis.

- **Rhythm.** Given the acceleration on the listing tag, choose
  between the 48 listed times and a substitute from the same list.
  The substitute preserves clicks 1, 17, 33 and 48, so the average
  pace in each third stays fixed.
- **Tag.** Given the listed times alone, choose between two sensors
  covering the train. The substitute plays no part in this decision.

We averaged both exchanges of each matched pair, then pairs within
list, lists within wearer and the six test wearers equally. Shifted
scores average the choices 17 s earlier and later. The original and
shifted choices use the same templates. Percentages are rounded.

| Rule | Rhythm | Shifted | Tag | Shifted |
| --- | ---: | ---: | ---: | ---: |
| Learned across wearers, independent of axis orientation (G) | 56.20% | 50.37% | 60.01% | 52.78% |
| Learned across wearers, signed axes | 54.30% | 49.54% | 58.31% | 49.93% |
| No training, squared length | 57.77% | 51.60% | 59.02% | 52.83% |

The main method uses five three-axis readings around a click. After
second differencing and normalization, average over the 48 clicks.
Call this five-row matrix V. The signed method uses its entries.
G uses the inner products between its rows, unchanged if the mount
rotates or reflects all axes together. The untrained rule sums the
squares of the entries of V. It rewards consistent deflections
without learning a preferred shape. It differs from taking the
[magnitude of each raw reading](../../theories/failed/clicks-without-direction.md).

Pooled across 1,640 choices G got **910 right and 730 wrong** on
rhythm, **978 right and 662 wrong** on tag. The signed rule got
889 and 951 right, the untrained rule 939 and 960. No ties.
Counting individual switches after scoring, G fixed 67 rhythm
errors and introduced 96 relative to the untrained rule. For tag
choice it fixed 97 and introduced 79. The pooled counts give more
weight to wearers with more trains.

## What passed and what broke

| Date | Pairs from lists a / b | G rhythm / shifted | G tag / shifted |
| --- | ---: | ---: | ---: |
| 29 Apr 2014, 119 | 143 / 126 | 56.76 / 50.69% | 60.90 / 53.24% |
| 19 Mar 2015, 078 | 77 / 97 | 53.30 / 48.68% | 52.92 / 52.11% |
| 31 Mar 2015, 090 | 94 / 97 | 49.22 / 51.96% | 57.42 / 53.20% |
| 1 Apr 2015, 091 | 91 / 95 | 61.66 / 51.25% | 66.17 / 52.20% |

**Rhythm failed.** The 090 comparison went backwards on both lists.
Removing the lists of wearer 5726 left 53.55% and a 3.00 point
gain over the shifts. The plan required at least 55% and five
points overall and under each such omission.

**Tag passed the planned comparison with shifted times.** Removing
each test wearer's own lists left 58.45-62.02% correct and gains
of 5.79-8.68 points. All four dates had positive gains. Refitting
without each training wearer left positive gains on both tasks
(4.08-5.43 points on rhythm, 6.62-7.86 on tag). The stronger claim
that training adds two points over the untrained rule failed for
both tasks (-1.56 and +1.00 points).

**Timing limit, added after [the recount by @YevgeniyMovsesov](https://github.com/DenisSergeevitch/whales2human/pull/4614#pullrequestreview-6544704349).**
The 17 s controls allow a movement pattern at the pace of the clicks.
They cannot establish a separate sensor deflection at each click.
We reproduced the shorter shifts on the three dates with local fits
on both tags (119, 090 and 091). Keep G, the pairs and both sensors
fixed. Add the same offset to every late time before conversion to
each tag clock, average the two signs, then weight lists within wearer
and wearers equally. G picked the listing tag 61.59% at zero, 61.32%
at 0.1 s, 60.46% at 0.25 s, 60.58% at 0.5 s and 54.49% at 2 s.

Across all six test wearers, a two-point gain on tag choice remains
possible. The descriptive 95% t intervals for G minus the untrained
rule are -1.17 to +3.16 points on tag and -3.01 to -0.12 on rhythm.
For each task take the six printed omission leads over energy.
Recover each individual lead as six times their mean minus five
times its omission lead. Use the mean plus or minus 2.57058 times
the sample standard deviation divided by sqrt(6). These post hoc
intervals ignore shared dates and competing sensors. They leave the
planned decisions unchanged.

**The hardest case still needed help.** On 078b no early block
qualified for local calibration. G chose the listing tag on 97 of
194 trials, exactly 50%, the same as the shifted mean. For the
second eligible late block it missed both the rhythm and the tag.

Giving each date equal weight yielded 55.24% for rhythm and 59.35%
for tag, against 50.65% and 52.69% shifted. Grouping 090 and 091
as one date group gave 55.17% and 58.54% against 50.33% and 52.69%.

### Removing both roles after scoring

In the planned omissions the excluded wearer's sensor could still
be the alternative on a companion's train. We therefore removed
every date involving that wearer and recomputed equal weights
among the remaining wearers. We kept the original rule and verdict.
The table gives gains over shifted times in percentage points.

| Wearer omitted | Dates removed | Rhythm | Tag |
| --- | --- | ---: | ---: |
| 6052 | 119 | +4.87 | +7.20 |
| 5759 | 119, 091 | +1.17 | +2.70 |
| 5151 | 078, 090 | +10.49 | +11.78 |
| 5133 | 078 | +5.20 | +8.75 |
| 5560 | 090 | +8.14 | +7.39 |
| 5726 | 091 | +3.13 | +4.68 |

Two tag gains now fell below five points. The result is sensitive
to which recordings remain. Repeated wearers and overlapping
windows preclude treating 1,640 choices as independent trials.

## What local calibration buys

On the three dates with enough early blocks on **both** tags
(119, 090, 091), an early signed template fitted to each tag
scored 65.52% on rhythm and 66.71% on tag. G scored 56.47% and
61.59% on exactly those late choices, weighting wearers equally.
This comparison changes both the source of training and the
representation. It cannot isolate a biological difference.

[T-2470](../../theories/failed/click-motion.md) used other dates
to predict the list. [#4268](../../discoveries/matched-search-rhythm.md)
and [#4269](https://github.com/DenisSergeevitch/whales2human/pull/4269)
tested matched rhythms with within-tag training. The four dates in
#4269 included 061 instead of 078 and used both halves for scoring.
Its 67.91% tag result has a different denominator.

## Split and limits

The [wearer split](plan.md#hold-out-wearers-and-dates-together)
excludes two would-be training tags whose wearers recur at test
(085a and 097a), an unknown wearer, a different sampling rate and
the whole 061 date with an uncertain [photo match](../../theories/current/tag-names.md).
The identity labels apply to the tag wearer. An unlabelled third
animal could occur on both sides of the split.

We excluded shared stretches and their margins, applied the 091a
time correction and kept 1,766 late blocks. Of these, 126 had no
partner under the timing rule, leaving 820 pairs. Missing marks
do not establish silence. The program prints counts per list and
the earliest missed late block per task. Clock error, tag vibration,
sensor placement and list construction can all affect these scores.
A useful next test would compare the trained and untrained rules
on new paired recordings with independently localized callers.

## Replay

Use [the T-2648 download instructions](../click-imprint/README.md#inputs-and-commands)
for S429C clall.txt and the 16 S06 prh10 files in the plan.
For S19A place the [retagged CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
in D/S19A under its original name. D is external to the checkout.
The program verifies all pins. No manual judgments after download.

Credit the Dominica Sperm Whale Project and original recording
teams, Tiago A. Marques for [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales),
Jacobs et al. for [S06 v2](../../SOURCES.md#s06-depth-and-posture)
(CC BY 4.0), Assayag, Gero, Paradise and Diamant for
[S19A](../../SOURCES.md#s19a-retagged-deployment) and @yesetsissenov
for [S1821W](../../SOURCES.md#s1821w-wear-estimates). We found no
separate data license for S429C or S19A. No source files redistributed.

From the repository root with Python 3.12 run

```sh
python -m pip install numpy==2.2.6 scipy==1.15.3
export OPENBLAS_NUM_THREADS=1
python -I experiments/rhythm-transfer/test_method.py &&
python -I experiments/rhythm-transfer/transfer.py "$D"
```

Expect eight tests. The rhythm decision prints `transfer False`,
the tag decision `transfer True` and both print `training adds value False`.
A separate program verified the disjoint IDs, rebuilt shared stretches
with a four-gap tree search, rematched the trains and independently
interpolated sensor readings and solved for the weights. It agreed
on the pair counts, primary scores, local benchmark and planned
omissions. This checks the arithmetic on the same observations.
