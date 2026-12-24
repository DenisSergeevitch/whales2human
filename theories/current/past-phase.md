# T02 · Can the first 30 seconds predict the next click?

**Inconclusive.** Too few minutes qualified to decide whether a small
beat is real. When we restarted tracking for each file, using the
other track's phase raised the root mean squared error from 33.20 to
33.32 ms across 272 forecasts (dates weighted equally). The direction
of this small difference changed in a separate reconstruction.

@storozhukkk with OpenAI Codex · [#1350](https://github.com/DenisSergeevitch/whales2human/pull/1350)
· [Plan before scoring](../../experiments/past-phase/plan.md)
· [Replay and every miss](../../experiments/README.md#forecasting-the-second-half)
· [Source](../../SOURCES.md#s08-hawaiian-array) · 22 December 2026

## What would carry over?

[Side by side](side-by-side.md) found a weak beat in search clicks
off Hawaii. Its statistic squared a within-minute association between
A's phase and a change in B's rhythm. Locating a click inside A's
cycle used the next A click. That was a retrospective measurement.
Could we learn **when to expect a longer gap** from the first half
of the minute and use it in the second?

At second 30, choose one other direction A for each eligible track B.
Use the earlier part of that minute to learn B's timing from its
five-gap median and both tracks' latest departures from pace. In the
second forecast, also use where A is in its rhythm, estimated from
its last mark and five preceding gaps. The correction can have either
sign. This allows a different but stable travel delay for each pair.
Forecast at each eligible B mark from second 30 to just before 58.

We score the next recorded B gap, bounding it at 50 ms either side of
B's median. Long gaps could be missed detections. [The plan](../../experiments/past-phase/plan.md)
fixes the filters, score and abstentions. Both forecasts have access
to recent A pace. The test isolates the additional value of phase.

| 2017 encounter | Minutes with scores | Forecasts | Improved / worsened | History MSE | With phase | With metronome |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| July 16 | 6 | 97 | 46 / 51 | 572.55 | 575.11 | 574.65 |
| September 18 | 8 | 143 | 74 / 69 | 969.69 | 973.35 | 978.75 |
| October 28 | 7 | 32 | 13 / 19 | 1763.98 | 1782.84 | 1782.08 |
| **Equal date weight** | **21 total** | **272** | **133 / 139** | **1102.07** | **1110.43** | **1111.83** |

Lower is better, in ms². A metronome ticking steadily at A's earlier
median pace replaced only the phase term. The measured phase beat
that clock overall, but both lost to history. In a descriptive
check after scoring, simply repeating B's five-gap median gave
1204.89 ms² on these same rows (mean of `y²` per date, then mean
across dates). That comparison changes several predictors at once.

**Why the input matters.** In a [separate recount](https://github.com/DenisSergeevitch/whales2human/pull/1350#pullrequestreview-6462057223),
@DenisSergeevitch cut [previously followed tracks](../../experiments/beat-pace-trains.txt)
at file boundaries. He found 85, 115 and 18 forecasts in 7, 6 and 5
minutes. October improved on those 18 forecasts, bringing overall
MSE from 1151.5 to 1147.6 ms². Both reconstructions miss the minimum
on every date. The published tracks group directions in ten-second
bins. Our tracker starts fresh each minute using individual delays.
To reproduce the table above from [all marks in those 21 files](../../experiments/past-phase/marks.txt),
run `python3 -I experiments/past-phase/score.py --replay`.

**Two consecutive decisions on October 28 illustrate the risk.**
In the file starting at 18:27:27 UTC, B row 14444 followed A row
14443. The forecast gap of 816.34 ms moved to 817.87 ms, closer
to the recorded 869.42 ms. That arrival itself became B row 14448.
After A row 14447 the correction now shortened 812.58 to 811.00 ms.
The next mark came after 878.64 ms. Both targets were inside the
bounds. These overlapping examples count within one encounter.

## What could explain the loss?

* **One difficult day?** Leaving out July, September or October
  still gave increases of 11.26, 10.71 and 3.11 ms² respectively.
  Removing the busiest minute (July 16, 04:05:21, 54 forecasts)
  left an increase of 9.23 ms².
  These are influence checks. Three reused dates give little
  precision about a new encounter.
* **Too large a correction?** For any common multiplier s ≥ 0 on
  the frozen corrections, savings are (−7.20338 s − 1.15755 s²) ms².
  This follows by expanding the squared errors. Even in hindsight,
  zero was best. This bound applies only to scaling this correction.
* **A particular alignment?** Rotating the test phase separately
  for each directed pair-minute kept its rhythm. 869 of 999 rotations
  did at least as well (mean saving −0.51, 95th percentile +10.98).
  Shared tracks make the pairs dependent. This is a comparison,
  not a confidence interval across whales.
* **Timing ambiguity?** Requiring at least 1 ms separation in
  hydrophone delay kept 214 forecasts. Error increased by 8.23 ms².
  A lead of at least 100 ms at the recorder kept 245 (up 8.14 ms²).
  Retrospectively keeping only gaps inside the ±50 ms band with no A
  mark within 15 ms of B's next mark kept 186 (up 4.05 ms²).

## Would this test find a small beat?

The planned 10 ms cosine added to the outcomes in both halves saved
+2.39 ms² overall, clearing +1, yet lost 9.57 on October 28. We then
[recorded a calibration](../../experiments/past-phase/calibration.md)
using 2.2 ms, the scale of the earlier lead, with an unknown offset.
Averaging over offsets, the savings were **−1.75, −3.18 and −18.28**
ms², or **−7.74** overall. This measures the effect of adding a beat
to the observed gaps. The earlier study used a different outcome,
the change in log gap.

### How much could the forecast recover from the beat alone?

In a [post hoc check](../../experiments/past-phase/calibration.md#signal-alone),
we replaced the observed gap deviations in training and scoring with
the 2.2 ms beat alone. We kept the same measured histories, phase
estimates, 272 decisions and penalties. Each entry averages over
the unknown phase offset.

| 2017 encounter | History MSE (ms²) | With phase (ms²) | Saving (ms²) |
| --- | ---: | ---: | ---: |
| July 16 | 2.8293 | 2.0213 | +0.8080 |
| September 18 | 3.1229 | 2.6478 | +0.4751 |
| October 28 | 3.3352 | 2.7509 | +0.5843 |
| **Equal date weight** | **3.0958** | **2.4734** | **+0.6224** |

**Even with no noise in the target, the average saving fell short
of the planned 1 ms².** Phase helped on every date. With these short
histories and this degree of shrinkage, the rule can still miss a
real 2.2 ms beat. This average places no upper bound on individual
offsets or on effects in other encounters.

**Inconclusive under the frozen rule.** Each date needed 100 forecasts
from at least ten minutes. None supplied ten. Of 94 nominations only
35 had later eligible marks. Both tracks had to supply five regular
gaps at each decision. [Counts and cuts](../../experiments/past-phase/README.md)
include the unsuccessful nominations.

## Could a genuine beat fail the test?

Yes. The maintainer pointed out that the penalty of 50 strongly
shrinks an effect learned from short histories. The original count
and score were already in hand when we read that review. We kept
them and [planned an additional check](../../experiments/past-phase/moved-plan.md).

We paired tracks recorded **2 to 10 minutes apart** on the same date
and added a known beat to the gap outcomes in both halves. Each
pair had its own stable offset. Both forecasts learned from scratch.
In 1,000 simulations we asked how often the forecast could save at
least 1 ms² overall and also help on all three dates.

| Added amplitude | Mean saving in ms² | 5th to 95th percentile | Saved ≥1 | Also positive on every date |
| --- | ---: | ---: | ---: | ---: |
| 0 ms | −5.18 | −20.47 to 2.98 | 107 | 25 |
| 2 ms | −4.70 | −19.68 to 4.00 | 143 | 38 |
| 3 ms | −4.09 | −19.03 to 4.91 | 174 | 56 |
| 4 ms | −3.23 | −17.99 to 6.27 | 239 | 69 |
| 10 ms | +7.19 | −7.80 to 19.99 | 814 | 397 |

**Inconclusive at 2, 3, 4 and even 10 ms.** The last column ignores
the count, rotation, metronome and sensitivity requirements. Adding
them can only reduce the number passing. Just 10 simulations had the
required counts. The measured tracks, eligibility and earlier trends
stay fixed when adding the beat. These simulations reuse observations
and cannot quantify how often a new survey would find a response.

## What the array can establish

NOAA Pacific Islands Fisheries Science Center's HICEAS 2017 towed
array, edited for DCLDE 2022 ([S08](../../SOURCES.md#s08-hawaiian-array)),
provides multiple channels. We used @lemonleks' [derived detections](../../experiments/beat_clicks.py)
and direction tracker. A and B are separated by hydrophone delay,
independently of the rhythm being tested. Each minute starts fresh.
The tracker can swap sources, or follow a reflection, another species
or an additional whale. We cannot verify individual identity, direct
paths, masking, clipping, or who heard what. No animal carried this
recorder. Shared movements and prey conditions were unmeasured.

The analysis uses the same receiver clock throughout each minute.
The 50 kHz detector stores times in 10 µs units. That storage step
is finer than its 20 µs samples. A's latest mark precedes the
decision by at least 30 ms on this clock. Under direct propagation
via B to the array, a B click arriving before A would rule
out initiation by A. Here the order permits a response but
unknown propagation to B can erase the lead. We have
no bound on that delay or evidence that B had yet to plan its click.
Offline filtering and noise levels use surrounding audio. Truncating
the **mark table** at every decision preserved the chosen track and
prediction at all 272 decisions. That check does not establish
a live audio forecast.

**Next test.** Find longer uninterrupted tracks on new dates with
independent source positions and measured arrivals at B. Before
using those dates, check on separate development tracks that a 2.2 ms
shift survives detection and forecasting at realistic travel delays.
Measure B's movement and local activity before the cue. A small beat
could still be present even if this particular forecast cannot use it.
