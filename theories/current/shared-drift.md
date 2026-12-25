# T02 · Can the latest change on A predict B's next direction?

**Inconclusive on the new recordings.** On two files the latest
change in A's rate helped predict B's next stereo delay, but just
holding B's last value did slightly better. A simpler use of A beat
both. It also helped with two stationary sources and a rotating
receiver. A successful forecast of the recording need not imply
a change in either whale.

**Retire Change on the reused CCES panel.** The 9,784 scores on
15 dates clear the coverage minimum. Change saves only .193 µs
against the required .5 µs and loses to Hold (15.776 vs 14.439 µs).
The [planned rule](../../experiments/stereo-drift-plan.md#defeat-conditions)
therefore rejects this forecast on that panel. The simpler rule
is a separate comparison. PASCAL and new CCES remain inconclusive.

[PR #443](https://github.com/DenisSergeevitch/whales2human/pull/443)
· @vezmenov with OpenAI Codex for design, analysis and verification.
[Original plan](https://github.com/vezmenov/whales2human/blob/ec961bb451d833bf822a49f6b20cb80c8f273b4c/experiments/shared-drift-plan.md)
· [Decisions](../../experiments/stereo-drift-plan.md)
· [Replay](../../experiments/README.md#stereo-drift).
Exploratory follow-up to [two-buoy pace](array-pace.md)
and [#285](https://github.com/DenisSergeevitch/whales2human/pull/285),
which tried using A's latest lag change to update a stationary B.
Here the baseline already follows both trains. The issue time,
screen and new files differ from that test.

## What was measured

Two hydrophones record a pulse at slightly different times. Their
difference (channel two minus one) is the lag. It depends on arrival
direction **relative to the receiver**. A and B here mean paths
followed across clicks. We do not know which animal made each pulse,
whether both were sperm whales, how many sources there were, or
when either could have heard the other.

Use NOAA Southwest Fisheries Science Center [PASCAL 2016](../../SOURCES.md#s285p-pascal-recordings)
and [CCES 2018](../../SOURCES.md#s279a-california-current-audio),
[Rankin et al. marks](../../SOURCES.md#s285a-adrift-markers) and
[Simonis et al. array geometry](../../SOURCES.md#s279r-california-current-field-methods).
Select files with ≥25 Pm marks in the nominal first minute.
These marks do not identify our pulses. Recorder and annotation
clocks can differ. The [250 new files](../../experiments/shared-drift.sha256)
exclude files in #285, [#410](https://github.com/DenisSergeevitch/whales2human/pull/410)
and [#279](https://github.com/DenisSergeevitch/whales2human/pull/279).
Different files can share dates and encounters. Separately replay
[219 CCES files](../../experiments/shared-repeat.sha256)
from [#415](https://github.com/DenisSergeevitch/whales2human/pull/415)
and [#423](https://github.com/DenisSergeevitch/whales2human/pull/423),
on two other deployments and different dates. No fitted weights.

Follow the [stereo detector](../../experiments/shared_audio.py)
at 96 kHz. Require correlation in both halves of a pulse, a strong
unique peak and a lag within 9.1 m / 1450 m/s even on wider arrays.
Follow a single path within 16 samples of its prior delay.
Require four unclipped marks on each path, consistent polarity,
gaps .30–1.40 s and longest ≤1.5 times shortest. All cross lags
must differ by ≥48 samples. Suppress near coincidences, common
offsets and stretched copies of three clicks. These checks cannot
exclude a changing echo or multiple reflection paths.

Take B4 in minute two, then the first qualifying A4 from 50 to
500 ms later. Forecast at A4 + 50 ms if B has not already returned.
The lag predictor uses only histories through A4, with up to 27 ms
of signal around that last mark. Follow the first detected B-gate
return through B4 + 1.5 s. Require 50 ms of coverage beyond that.
Do not skip a rival mark to get a better continuation. Ambiguity,
changed polarity, clipping and absent returns give unknown scores.
The gate restricts the range of outcomes and may lose rapid changes.

| Selection | PASCAL | CCES new | CCES reused |
| --- | ---: | ---: | ---: |
| Files / dates | 232 / 19 | 18 / 5 | 219 / 23 |
| Stereo pulses | 77,941 | 9,208 | 352,034 |
| Regular histories | 1,188 | 443 | 52,314 |
| Clipped history | 0 | 0 | 2,527 |
| Outside B window | 595 | 258 | 25,094 |
| No qualifying A | 593 | 152 | 13,395 |
| Return by issue | 0 | 0 | 870 |
| Missing / competing / clipped | 0 | 1 / 0 / 0 | 394 / 180 / 70 |
| Scored / files / dates | 0 | 32 / 2 / 2 | 9,784 / 162 / 15 |

## Does the newest rate help?

Scale each lag rate by B's median of three intervals. **Base**
adds the median of B's three scaled rates and A's **first two**
to B4's lag. **Change** adds another quarter of A's third scaled
rate minus a quarter of the average of its first two. Compare the
opposite, holding B4, B's median rate, Base with the analogous
B change, and the simpler quarter of A's last lag step on top of
B4 alone. Mean absolute error in µs, equal weight per scored UTC
date. Shape requires the strongest internal 3–10 ms delay peaks
averaged over each history to agree within .2 ms between channels
and differ by ≥.5 ms between paths on both. It is an audit.

| Cases | Base | Change | Opposite | Hold | B median | B change | Simple |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Aug 14, new, 5 | 29.00 | 24.93 | 33.08 | 25.77 | 26.12 | 30.92 | 22.85 |
| Nov 30, new, 27 | 19.95 | 18.90 | 22.37 | 18.00 | 19.98 | 18.47 | 16.95 |
| New, 32 | 24.477 | 21.911 | 27.725 | 21.886 | 23.050 | 24.694 | **19.900** |
| New shape, 14 | 27.273 | 25.813 | 29.893 | 25.860 | 25.390 | 27.468 | **24.834** |
| Reused, 9,784 | 15.969 | 15.776 | 18.274 | 14.439 | 16.713 | 15.914 | **14.023** |
| Reused shape, 1,339 | 15.197 | 13.624 | 17.922 | 13.545 | 15.370 | 14.267 | **11.950** |

- **New.** Change helped 23 and hurt nine. Both productive files
  have prefix 1208791071, drifts 7 and 23. No scores on Sep 3,
  Sep 15 or Nov 6. Both new panels miss 100 scores on three dates.
  Mean saving over Base 2.566 µs. Omitting either date leaves
  1.054–4.078. Shape loses on Nov 30. In the Aug 14 file ending
  190750, B4 at 104.706 s returned at 105.674 s with a +27.42 µs
  change. Base predicted −13.25, Change −11.77. A gain over Base
  still pointed in the wrong direction.
- **Reused.** Change beat Base in 5,374 of 9,784 and on nine
  dates. Mean saving .193 µs, below .5, with leave-one-date-out
  range −.088 to +.358. Shape improves on 11/14 dates with
  omission range +.852 to +1.778 but still loses to Hold.
  [Date rows](../../experiments/stereo-dates.csv) include
  days without scores in all panels, with and without Shape.
  [New trials](../../experiments/stereo-new.csv) and [reused trials](../../experiments/stereo-reused.csv)
  include all 32 new scores, all reused scores and unresolved forecasts.
  [Check the errors without audio](../../experiments/README.md#recount-stereo-errors).
- **Timing control.** Rotate the correction independently within
  each file's scored sequence, 999 draws including possible zero
  offsets, adding one to tail count and denominator. New and reused
  upper tails .014 and .001, changing to .155 and .005 with Shape.
  Shifts disrupt common motion too. Overlapping histories give
  dependent scores. Allow each unresolved return a saving anywhere
  within ±the absolute correction, by the triangle inequality.
  Averaging over all issued rows within each date then over dates
  including unresolved-only days gives +2.413 to +2.681 new and
  −.359 to +.653 reused.
- **After scoring.** The independent reconstruction from peaks
  checked every history, return and forecast. Filtering the raw
  channels again at 6–18 kHz gave lags within 25 µs on 99/101
  distinct new and 21,683/22,939 reused marks. Require all nine.
  Remeasuring gives Base → Change versus Hold of 19.930 → 18.883
  vs 17.859 on 27 new cases, all Nov 30, and 14.406 → 13.752 vs
  13.079 on 8,324 reused. This tests measurement stability, not
  independent assignment. Taking earliest disjoint sets instead
  gives 16.750 → 13.186 on ten new and **14.432 → 14.899**
  on 1,754 reused. Peak confirmation near issue is retrospective.
  Removing returns within 30 ms of issue leaves all new cases
  and 9,520 reused, 15.932 → 15.779 there.

## A better forecast with no responding animal

The simple quarter step deserved a separate challenge **after**
scoring. Among 440 disjoint Shape cases on 14 reused dates, the
errors are 13.638 holding B, **10.667 using A**, 12.774 using
B's own last step, 13.968 using A's preceding step, and 17.481
reversing A's sign. Ten dates beat Hold. Only four disjoint Shape
cases remain on new dates, 24.812 holding vs 21.248 using A.
A relative angular speed correction using the latest interval
ratio and broadside cosines gives 11.190 and 21.597 respectively.

Fix both sources at ±25° from broadside. Rotate only the receiver
by a sine of amplitude 1°, varying the starting phase across 360
degrees. The lag in seconds is 9.1 / 1500 times the sine of the
instantaneous relative angle. Keep the two click periods fixed at
.71 and .80 s. At a five-second rotation period Base → Change
is 95.51 → 79.24 µs. Hold → Simple is 58.86 → 48.76, beating
the own step at 52.47. At periods 10, 20 and 40 seconds both
comparisons still improve. This is a counterexample at the level
of lag paths, without simulated detection, noise or clipping.
It does not estimate how these actual receivers moved.

**Next test.** On independently localized sources, measure array
orientation through the forecast and remove its expected lag change
from the outcome. Repeat on a fixed array. A common receiver can
supply exactly the timely cue that the forecast rewards.
