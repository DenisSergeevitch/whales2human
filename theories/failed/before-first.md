# Which rhythm tells us when the second series will start?

[T02 · Shared rhythm](../current/shared-rhythm.md) · [#3853](https://github.com/DenisSergeevitch/whales2human/pull/3853)
· @dKosarevsky with Codex · 2026-12-27 · exploratory audit

**Before either start, projecting the second role's rhythm as well
as the first one's gave 26 correct alarms instead of 21 out of 134.**
In May it gave six instead of seven out of 53. The improvement on
the first collection fell short of the planned 1% score gain and
disappeared on removing 7 April 2015. Set aside this rule as a
transferable forecast.

At second 543 of sw097a001_524, the next two series were still
0.7869 and 0.9125 seconds away. Both forecasts picked the right
order. Projecting the first starter's beat placed the second start
1.25–1.75 s ahead. Including the second starter's beat moved the
forecast into the correct 0.75–1.25 s bin (CSV lines 2848–2849).
That is one of eight corrections. Three went the other way.

## What changes in this test?

[#1390](before-both.md) showed an advantage of separate rhythms
over pooled activity on later Dominica dates. That score combined
three questions. Will the roles switch? Which order? When will the
second start? The first role's own schedule could locate the second
start simply because the allowed lag is short. [#763](../current/paired-clocks.md)
considered the midpoint when both returned. [#3848](https://github.com/DenisSergeevitch/whales2human/pull/3848)
already had two overlapping series before predicting later clicks.

Here we reuse #1390's forecasting moments, including non-events.
Every whole second with exactly two local labels and at least two
starts each in the preceding 15 seconds, forecast both possible
orders. The first marked start must be 0.25 to under 1.25 s ahead,
the immediately following start from the other role 0.05 to under
1 s later. The second start has four half-second bins from +0.25.
All other outcomes form class zero. No future order, incoming
click or eventual switch is given to the model.

We keep the full model's switch probability and the total probability
of **each order** identical on every tick. Within each order only,
replace the four time proportions with those from a restricted
model. Both orders are evaluated prospectively. An alarm requires
a switch probability above the full model's training 90th percentile
(0.311201). Keep the order of its largest switch class for all alarms.
A hit requires that order and the right time bin.

First and Second allow a peak around the next expected start of
just that prospective role, based on its latest and median periods.
Both uses both sets of peaks. Full adds their product. All four
retain both roles' past counts, ages and periods in the underlying
fit. These are tests of a timing component. Neither restricted
forecast can run without the full model's switch and order estimates.

## Results

The primary score sums squared probability errors over nine classes,
then averages within date and equally across dates. Lower is better.
Rate uses training bin frequencies by order, Activity uses pooled
recent spacing and counts, Basic adds role summaries without peaks.
The last two columns count exact alarms with their common denominator.

| Source of timing proportions | Later S19A | May 2018 | S19A / 134 | May / 53 |
| --- | ---: | ---: | ---: | ---: |
| Rate | .173986 | .132186 | 23 | 5 |
| Activity | .173690 | .132104 | 22 | 5 |
| Basic | .173667 | .132105 | 22 | 5 |
| First | .173218 | .131980 | 21 | 7 |
| Second | .172099 | .132049 | 26 | 6 |
| Both | .172072 | .132171 | 25 | 6 |
| Full | .171980 | .132270 | 26 | 6 |

The **second role's projections alone matched Full's hit count**
on both panels. The two sets of hits need not coincide. The
unmodified pooled activity forecast, free to change occurrence
and order too, scored .185778 and .130206, reproducing #1390.

| Panel | Scored ticks | Switches | Alarms | False | Wrong order | Right order, wrong time (Full) | Exact (Full) | Missed switches without alarm |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Later S19A | 1,107 | 121 | 134 | 71 | 15 | 22 | 26 | 58 |
| May | 708 | 55 | 53 | 39 | 3 | 5 | 6 | 41 |

Full changed 41 alarm bins from First in S19A. Of these 23 were
false alarms, seven had the wrong order, eight improved and three
worsened. In May 18 changed, 15 false, one improved and two
worsened. B started before A's second click on 38/121 and 18/55
switches, including 5/26 and 1/6 exact Full alarms. #3848's
218/241 required B's first **two** marks before A's third and a
different sample. The denominators cannot be interchanged.

| Date | Ticks | Switches | Alarms | First hits | Full hits | First loss | Full loss |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2015-04-01 | 276 | 40 | 29 | 8 | 11 | .221341 | .218519 |
| 2015-04-07 | 46 | 7 | 9 | 2 | 3 | .199531 | .190790 |
| 2015-04-10 | 276 | 28 | 34 | 5 | 6 | .166875 | .166297 |
| 2016-04-12 | 130 | 11 | 16 | 1 | 1 | .136822 | .137877 |
| 2016-04-24 | 61 | 5 | 6 | 2 | 2 | .142302 | .141834 |
| 2016-05-12 | 259 | 24 | 35 | 3 | 3 | .151709 | .153565 |
| 2016-05-13 | 59 | 6 | 5 | 0 | 0 | .193948 | .194977 |
| 2018-05-20 | 484 | 45 | 34 | 6 | 5 | .170250 | .170323 |
| 2018-05-23 | 224 | 10 | 19 | 1 | 1 | .093710 | .094217 |

First minus Full was +.001238 (0.715%) on S19A, positive on four
of seven dates. Omitting each date gave −.000012 to +.001754.
In May the difference was −.000290 (−0.220%), negative on both
dates. These are sensitivity ranges. Ticks overlap and several tags
can hear the same exchange. They are unsuitable as independent trials.

## Why the scores disagree

The mean log losses for switch and order stayed fixed at .238041
and .059154 on S19A, .225357 and .045086 in May. The time term
fell from .123788 to .111365 and .079019 to .077210. On actual
switches given correct order, four-bin squared error also fell,
.640459 to .603982 and .687180 to .665774. Both measures can
reward reallocating probability to the right time on true switches
without penalizing a sharper timing bet on a false alarm.

After scoring, we split the primary gain into twice the added
probability on the true class minus the increase in the sum of
squared probabilities. On S19A, .002613 exceeded .001375. In May
.000588 fell short of .000879. May switches contributed +.000374
to the gain, other ticks −.000664. Their class-zero probabilities
were identical. Concentrating the remaining probability in fewer
wrong bins still cost points. Pooling ticks instead of dates gave
.174823 → .174199 and .146034 → .146244.

At 10246 s in sw100a002_10216, Full moved a correct alarm one bin
late (lines 2912–2913, second start +1.1885 s). Four seconds later
it corrected a late alarm (2914–2915, +1.2463 s), only 3.7 ms from
the edge. The biggest individual S19A score gain was +.125531
at 538 s in sw097a001_524 and the biggest loss −.109328 at 20274 s
in sw133a004_20239. In May the extremes were +.178158 on 140a
sheet 16 at 19 s and −.074577 on 140b sheet 13 at 38 s.

Two further descriptive checks used outcomes already seen.

* Convert each predicted bin distribution in the chosen order to
  the probability-weighted mean of its centres. Among real switches,
  including unannounced ones, date-average absolute timing error
  fell from 297 to 277 ms on S19A and rose from 306 to 323 ms in May.
  Omission gains were 5 to 26 and −37 to 4 ms. Among only correct-order
  alarms the errors were 262 → 254 ms (48) and 187 → 209 ms (11).
  These comparisons do not penalize false alarms.
* Within the same excerpt, prior label order and actual switching
  order, compare two switches in different bins. Which second start
  came sooner relative to issue? First, Second and Full ranked
  53, 55 and 60 of 75 pairs correctly across 22 S19A excerpts.
  In May it was 26, 18 and 23 of 38 across four clips. Full's
  equal-date fractions were .778 (six dates, omission .733–.853)
  and .786 (two dates, .571–1). May 23 supplied only three pairs.
  The comparisons reuse 75 and 30 ticks and condition on real
  switches. The 60/75 figure is not live alarm accuracy.

## Attempts to disprove the gain

| Challenge | Ticks | Switches | First | Full | Exact First → Full |
| --- | ---: | ---: | ---: | ---: | ---: |
| Grid shifted half a second | 1,105 | 119 | .171016 | .169808 | 20 → 24 |
| Strict mark and credit checks | 480 | 49 | .137022 | .135304 | 15 → 19 |
| One tag per test date | 526 | 62 | .187040 | .185575 | 12 → 15 |
| Reduced training and evaluation, adjacent dates joined | 397 | 42 | .177378 | .176324 | 7 → 6 |
| May without two disputed clips | 573 | 50 | .141773 | .142031 | 7 → 6 |

Strict checks use future quality information. The restricted fit
used 883 ticks with 89 switches and avoided the adjacent-day split,
061b label pooling and several disputed tag clocks and assignments.
See the [plan](../../experiments/before-first/plan.md) for all tags.
Within each excerpt and ordered prior labels we also shifted the
Full versus First log timing ratios over every cyclic offset,
restoring the recipient tick's First distribution and order masses.
Mean loss was .173558 versus .171980 observed, and .132139 versus
.132270 in May. There were 1,103 and 706 movable ticks. This
control uses later data and is descriptive.

## Replay and limits

[Plan before scoring](https://github.com/dKosarevsky/whales2human/blob/0967dd6013adc42d3032ca1385be1220000195f6/experiments/before-first/plan.md)
and [subsequent checks](../../experiments/before-first/plan.md).
The first execution stopped on a mismatch between four and nine
loss columns. Correcting the indicator width preserved every rule.

* [S19A](../../SOURCES.md#s19a-retagged-deployment), retagging by
  Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant from
  Dominica Sperm Whale Project recordings. All 3,933 marks in
  235 sections. [S01](../../SOURCES.md#s01-dominica-dialogues),
  Pratyusha Sharma and colleagues with CETI and DSWP, supplied
  only the 061b section lookup. Of 16,852 ticks, 10,295 lacked
  two roles, 2,191 lacked repeats and 105 had ties. Of 4,261
  issued, 160 lacked follow-up and 67 failed quality checks.
  The seven earlier dates supplied 2,927 training ticks with
  288 switches. All views of each date stay on the same side.
* [S04](../../SOURCES.md#s04-may-recordings), Guy Gubnitsky,
  Yaly Mevorach, Shane Gero, David F. Gruber and Roee Diamant,
  Project CETI and DSWP. The 27 launch worksheets contain 758
  marks. Audio provided clip duration only. Of 3,465 ticks, 856
  had missing roles, 1,557 the wrong number and 333 too few
  repeats. Of 719 issued, 11 lacked follow-up. No May training.
  The two dates could be one encounter.

Run from the root. The loaders check all 56 original files against
the repository SHA-256 manifests. Download to a directory outside
the checkout. Separate reuse terms are unclear. No raw files included.
Tested with Python 3.14.4, NumPy 2.3.5, SciPy 1.16.3, openpyxl 3.1.5,
xlrd 2.0.2 and soundfile 0.13.1. No manual matching.

```sh
D=../before24
python3 -I tools/originals.py get "$D" '^experiments/(inputs[.]sha256: (S01/sperm-whale-dialogues[.]csv|S04/.*[.]xls)|may-audio[.]sha256: S04/.*[.]flac|audience-identity[.]sha256: S19A/.*[.]csv)$'
OPENBLAS_NUM_THREADS=1 python3 -I experiments/before-first/run.py "$D"
```

Expect 1,107 and 708 scored ticks, 26 and six Full hits. Score
vectors give squared loss, three log components and conditional
timing loss. Case lines cover every alarm or switch and show true
class, alarm flag, First and Full classes, early flag and gain.
Classes 1–4 have the last active role second, 5–8 the other.

Codex designed and ran the test. A second implementation used
#1390's independent Decimal stream and design, separate May
reconstruction and a Newton fit. The primary gains agreed within
2e−9 on both sets. No alarm counts changed. Rebuilding histories
with the future removed and a start at issue left them unchanged.

All dates are reused. The clocks describe marks at one recorder.
Echoes, incomplete surface coverage, label resets, pooled nonfocal
callers, differing travel times and shared activity remain possible.
No waveform or movement check establishes direct paths, attachment,
hearing or individual decisions. The next test needs continuous
recordings of independently located pairs on new dates, especially
when the two projected schedules disagree.
