# T-119 · Can one whale's feeding clicks predict another whale's tilt?

**The peak count failed the two-day test.** After correcting the tag
clocks, adding the number of peaks in one whale's click rate reduced
mean squared error by 0.24% on July 1 and increased it slightly on
July 5. We required a 2% reduction on each date. The model learned
the opposite of the predicted effect. Of 202 forecasts, 101 moved
closer to the actual tilt measure and 101 moved farther away.

**Measurement check in [#234](https://github.com/DenisSergeevitch/whales2human/pull/234).**
The [bin recount](buzz-recount.md) shows that a pause in a falling
rate can register as another peak. Requiring a rise and fall changed
42 of 87 distinct cues. The predicted positive effect still failed.
The scores below retain the published summary field.

A sperm whale sometimes makes a rapid series of clicks, a *buzz*, during
a prey pursuit. If repeated peaks in click rate mark prey that are hard
to track, another whale nearby might also have to tilt up and down more.
A shared prey layer or a change already underway could explain that
pattern without either whale listening to the other.

## What could we predict at the start of a pursuit?

We used [Isojunno and Miller's buzz summaries](../../SOURCES.md#s101b-buzz-tables)
from male sperm whales tagged off Norway. At the recorded onset of B's
buzz, predict how much B's nose-up or nose-down angle varies over that
buzz. The score uses the square root of the published angular variance
of pitch, on a 0–1 scale. It cannot tell us whether B dived or rose.
Each forecast is conditional on a pursuit already beginning.

- **History** uses B's last recorded pursuit, including earlier pitch,
  depth, vertical velocity, acceleration, duration, clicks and time since
  it ended. **Repeat** simply carries forward the last pitch measure.
- **Context** adds movement, depth, duration, maximum click rate, quality
  and timing from A's latest eligible buzz, plus the earlier depth
  difference between the whales.
- **Peaks** adds one measurement, the number of rate peaks in A's buzz
  from half-second bins, transformed as log(1 + count). The prediction
  was that more peaks would raise B's expected pitch variability.

B's immediately preceding buzz had to end within ten minutes before the
forecast. A was on a different tag and finished 30–600 seconds earlier.
The 30 s margin allows for clock and travel time uncertainty.
We used the [recording origins](../../SOURCES.md#s148m-norwegian-minute-records)
for elapsed times and kept the absolute [2017 cutoffs and experimental
runs](../../SOURCES.md#s101t-paired-tag-times) fixed.

These tags identify different wearers independently of their timing.
There is no measurement here of the distance between them at the cue,
a direct arrival at B or whether B heard it. We rely on the authors'
audio review. Other animals' clicks, echoes or missed clicks could affect
the counts. No waveform was reassigned.

## Which buzzes were actually in the past?

**Correction after review.** The [superseded analysis](https://github.com/ildarshidullin-png/whales2human/blob/8887e3012578096a57d7defc939191bed4618267/theories/failed/buzz-peaks.md)
added elapsed seconds to printed attachment times. The minute archive
defines elapsed time from the start of recording. Following the
[review](https://github.com/DenisSergeevitch/whales2human/pull/119#pullrequestreview-6431570861)
and work in [#101](https://github.com/DenisSergeevitch/whales2human/pull/101)
and [#148](https://github.com/DenisSergeevitch/whales2human/pull/148),
we repeated the analysis on the same, already inspected dates.
For each tag, `Start_UTC − sfromtot` is constant across all minute rows.

| Date | Tag | Recording start UTC | Difference from printed attachment label |
| --- | --- | --- | ---: |
| 2005-07-18 | 199a / b / c | 11:05:47 / 12:43:15 / 14:57:12 | −7200 s each |
| 2017-07-01 | 182a / b | 16:55:53 / 17:17:16 | −282 / 0 s |
| 2017-07-05 | 186a / b | 17:03:51 / 23:08:58 | 0 / +5 s |

Before any model filters, 1,220 of 1,282 buzz starts fell in minutes
with known counts. Summing the smaller of the two counts in each
minute gave 1,220 compatible starts, out of 1,235 in the minute archive.
Using the [2005](../../SOURCES.md#s95t-norway-deployment-clocks) and
[2017](../../SOURCES.md#s101t-paired-tag-times) labels directly gave
647 compatible starts among 1,220 covered, with different coverage
in 2005. The same recordings appear in both sources. Minute counts
cannot establish exact synchronization or one-to-one matches.

We reselected A for each B before fitting and scoring. All 294
training triples stayed the same. Among B pursuits in both versions,
"changed" means a different A supplied the cue.

| Test date | Old | Same A | Changed A | Lost B | Added B | Corrected |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| July 1 | 81 | 28 | 34 | 19 | 13 | 75 |
| July 5 | 128 | 122 | 5 | 1 | 0 | 127 |

On July 1, **27 old A buzzes had yet to finish** at the corresponding
forecast times, counting each use. Two more ended less than 30 s
earlier and 15 more than 600 s earlier. On July 5 the counts were
0, 2 and 1. The original ±15 s check missed the large offset.

- At `sw17_182a_41`, the old `182b_34` finished 52.3 s **after**
  onset. Its replacement `182b_33` ended 30.3 s before onset.
- At `sw17_182b_84`, the old `182a_76` went from 57.4 to 339.4 s
  earlier. It was still eligible, but `182a_78` ended only 89.5 s earlier.

The superseded 209-case run raised error from .01693465 to .01694876,
with 102 closer, 107 worse and rotation tail .954. Its hindsight
ceilings of 0.5821% and 0.0034% are superseded too. Both versions and
the full list of changed rows can be [replayed](../../experiments/README.md#buzz-peaks-and-pitch).

## Score on separate deployments

Fit once on three tags deployed 18 July 2005. Keep each pair from
July 2017 together through midnight. These deployments also appear in
[#101](https://github.com/DenisSergeevitch/whales2human/pull/101), which
tested maximum rate and acceleration. They were held out for this
forecast only. We have two test groups, regardless of how many pursuits
they contain. Lower mean squared error is better. Average within each
recipient, then equally across recipients and dates.

| Deployment | B pursuits | Distinct A buzzes | Repeat | History | Context | Peaks | Closer / worse |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2005 training | 294 | 121 | .01937121 | .01147674 | .01113279 | .01112226 | 165 / 129 |
| July 1 | 75 | 36 | .04103584 | .02025343 | .02087333 | .02082323 | 38 / 37 |
| July 5 | 127 | 51 | .00789750 | .01198378 | .01189236 | .01189299 | 63 / 64 |
| Both test dates | 202 | 87 | .02446667 | .01611861 | .01638285 | .01635811 | 101 / 101 |

The [first plan](https://github.com/ildarshidullin-png/whales2human/commit/4bb69472620f8ab3737eb105eac16a072fcc002a)
required a positive effect and at least 2% saving on **each** day.
The training slope was −.001794 per standard deviation. On each date
one recipient improved (182b, 186a) and one lost accuracy (182a, 186b).
B's own history beat both models overall. Repeating B's previous
pitch measure won on July 5.

**A miss.** At `sw17_182b_84` the corrected forecast moved from .342647
to .342636 against .610782 observed. At `sw17_186b_138` the adjustment
helped (.138 to .136, actual .008), then hurt on the very next pursuit
(.045 to .043, actual .166).

## Could the weight alone explain the failure?

The [check specified after training](../../experiments/buzz-peaks-plan.md#t-119--after-training-and-before-either-test-date)
isolates the part of A's log count left over after predicting it from
context. Call it R. The two ridge fits differ by a constant times R
before clipping. Neither model needed clipping. Reversing the learned
sign made forecasts worse than context alone on both dates (.02092623
and .01189399).

After scoring, we gave the rule an unfair advantage. For each day
separately, how low could error go if we already knew all the outcomes?
Keep the trained context prediction fixed and add **any** multiple of R.
Between successive weights where a prediction reaches 0 or 1, the
squared loss is quadratic. Checking its minimum and every boundary
also covers clipping. Outside the last boundaries all predictions are
constant.

| Test date | Lowest possible error in this family | Largest possible saving | Best direction |
| --- | ---: | ---: | --- |
| July 1 | .02039874 | 2.273664% | Negative |
| July 5 | .01189231 | 0.000469% | Negative |

With the corrected times even this simple adjustment could in
principle clear 2% on July 1, in the opposite direction to the
hypothesis. July 5 still rules out that saving for this particular
adjustment and sample. Other cues and future encounters remain open.

## Try to break the comparison

Rotate A's peak counts among similar pursuits on the same tag, keeping
depth band, duration band, B history and repeated use of each A intact.
Of 87 A buzzes, 85 could change value. **315 of 999** rotations did at
least as well as the actual alignment (plus-one tail .316). The middle
95% of rotated gains ran from −.00001592 to +.00005122. This range
describes the timing control. Two dates give little information about
uncertainty across encounters.

| Check | B pursuits | Context error | Peaks error |
| --- | ---: | ---: | ---: |
| First eligible B per A | 87 | .01317338 | .01313015 |
| A passed the stricter acoustic filter | 110 | .01463034 | .01460644 |
| B's previous pursuit began after A ended | 153 | .01750736 | .01750473 |
| B's previous pursuit ended ≥30 s earlier | 134 | .01334812 | .01329450 |
| Exclude windows touching experimental runs | 202 | .01638285 | .01635811 |
| Reselect with A clock −15 s | 206 | .01634325 | .01631592 |
| Reselect with A clock +15 s | 200 | .01654023 | .01650945 |

Pitch was filtered. Allowing 30 s after B's earlier pursuit to reduce
possible smoothing across the boundary gave small gains on both dates.
With hindsight the savings in this subset could reach 11.112% and
0.202%. Removing recipient 182b or July 1's 21:00 UTC hour erased the
primary gain. Dropping each most reused A in turn preserved it (six
uses on July 1, two tied at 13 on July 5).

### What about the very next pursuit?

The primary rule can reuse A. A newer buzz from A's tag ended inside
the 30 s margin in 4 cases on July 1 and 24 on July 5. In a separate
**post hoc** check require B's previous pursuit to have finished before
A's buzz ended, with no later start on A's tag through B's onset. There
were 20 such cases on July 1 and 17 on July 5. The negative adjustment
helped in **23 of 37** and reduced error from .01322960 to .01312786.
The gain survived each single-case deletion and appeared in all four
recipients. July 5 fell below the 20-case floor and shifting counts
within this subset worked at least as well in 399 of 999 rotations.

## Coverage and limits

Counts below are sequential exclusions from the seven tags in the
[original table](../../SOURCES.md#s101b-buzz-tables). Every scored B
has a pitch outcome. The table cannot establish uninterrupted coverage,
the onset of a maneuver or what happened between marked pursuits.

| Date | Rows | After pair cutoff | No recent B history | No A in window | Unclassified | Missing measures | Scored |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2005 | 586 | — | 56 | 200 | 36 | 0 | 294 |
| July 1 | 230 | 63 | 44 | 45 | 3 | 0 | 75 |
| July 5 | 466 | 29 | 39 | 216 | 51 | 4 | 127 |

The four incomplete comparisons lack earlier rate or peak data on
186a. We used the presence of the source study's classification to
identify its analysis set, never the class as a predictor. Audited
boundaries and inclusion depend on retrospective review. The click
counts are derived summaries. We cannot recount individual clicks
from this input.

**Next test.** On new paired deployments measure the signal reaching
B, track B's pitch continuously before the first arrival and record
the prey layer. Forecast the first change in tilt before B begins a
buzz. This would separate an impending maneuver from one already in
progress and a shared change in prey depth.

[Replay and independent check](../../experiments/README.md#buzz-peaks-and-pitch)
· [Plan and iterations](../../experiments/buzz-peaks-plan.md)
· [Log](../../LOG.md#contributions) · [PR #119](https://github.com/DenisSergeevitch/whales2human/pull/119)
