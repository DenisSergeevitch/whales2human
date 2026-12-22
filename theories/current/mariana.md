# Does an intervening track predict a longer gap in the Marianas?

[T02](shared-rhythm.md) · @vezmenov · [#462](https://github.com/DenisSergeevitch/whales2human/pull/462)
· [Plan and decisions](../../experiments/mariana-plan.md)
· [Replay](../../experiments/README.md#mariana-directions)

Extending the previous gap by 10% made the next click harder to
predict. Mean absolute error rose from **153 to 188 ms**. All 55
comparisons came from one event. The second day could never have
provided a comparison under the angular separation rule. Whether
one animal delayed another remains open.

## Where the clicks came from

NOAA's [2018 Mariana Archipelago Cetacean Survey, S462M](../../SOURCES.md#s462m-mariana-detections)
provides a separate deployment from the Watkins tapes in
[#459](https://github.com/DenisSergeevitch/whales2human/pull/459).
I kept the same extension but changed the time window and path
test before scoring. The DS3 sample is stored as reference material
for a later survey. The file names and event labels support treating
Pm110 as candidate sperm whale detections. I have no independent
species check for each event or interpretation of the suffix 110.

- Of 159 events, 14 carry this label. Across detectors 440 of 1,943
  distinct detection IDs belong to multiple detectors. The first
  intake stopped here. I allowed multiple memberships before scoring
  and kept detector 1 throughout. Each of its 1,503 IDs has two
  channel rows agreeing on time, angle and error.
- Of 1,736 IDs in the long reference list, five link to these
  events, all to OE13. The other 1,731 cannot supply linked angles
  here. All 20 in the list named `event18` link to OE29. Joining
  by the number in the file name would assign them to the wrong event.
- Read stored UTC times rounded to microseconds. Resolution of the
  exported numbers does not establish accuracy. Keep only the first
  detection in each chain with consecutive gaps ≤20 ms. July 12
  has 12 events and 1,464 → 1,291 detections. July 13 has two
  events and 39 → 39. There is no continuous coverage claim.

## What was predictable at the second B mark?

At B2 use the last previous mark within .025 of its recorded angle
as B1. Require 200–1,500 ms between them. An intervening A2 at least
40 ms from both ends must have its own such predecessor A1. Every
A versus B angle difference must exceed the sum of the two supplied
errors. Require one such A pair, skip several, and keep zero as a
comparison. Use only preceding marks to define the cue within these
retrospectively annotated events.

Predict the next mark within .025 of B2 in 1.5 s. A first link
within 40 ms is too early. Compare 1.10 times B's previous interval
with simply repeating it. A cue needed ≥5 scored examples on each
date, improvement on both, ≥5 ms equal-date saving, a larger gain
than without a cue and more targets than each rotation.

| UTC date | Group | Issued | Unknown | Early | Scored | Improved | Repeat MAE, ms | Extend MAE, ms |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2018-07-12 | Cue | 59 | 4 | 0 | 55 | 14 | 153.145 | 187.500 |
| 2018-07-12 | No cue | 957 | 110 | 10 | 837 | 199 | 152.583 | 183.567 |
| 2018-07-13 | Cue | 0 | 0 | 0 | 0 | — | — | — |
| 2018-07-13 | No cue | 31 | 5 | 0 | 26 | 2 | 25.654 | 77.873 |

Seven more histories on July 12 had multiple candidates. Omit
OE16 or July 12 and no scored cue remains. Omit any other event or
July 13 and the 34.355 ms harm is unchanged. The one-date sign
reference gives 2/2 flips at least as favorable as observed.
There is no estimate of variation across supported days.

A useful exception has B IDs 6663000480, 6663000486 and 6663000501.
The gap grew from 806 to 1,270 ms. Extending saved 80.6 ms. For
6663000553, 6663000568 and 6663000575 the gap fell from 1,428 to
595 ms. Error increased from 833 to 975.8 ms.

## Could day two have helped with different neighbors?

For each pair divide the absolute angle difference by the sum of
the two errors. The largest ratio in a window is the smallest
multiplier of the errors that permits a common constant angle
there. At this multiplier every two closed intervals overlap,
so their largest lower end is no greater than their smallest
upper end. Every four-mark history fits in three seconds.

Across **all** pairs at most three seconds apart in each event,
even before thinning, July 13 needs at most **0.224576**. No pair
could clear 1. July 12 reaches 1.939659 on OE16 (6663001146 and
6663001147), 1.939446 after thinning. OE17 reaches 1.059308,
OE18 reaches 0.907818 and every other event stays below 1.
These are bounds in the stored coordinate, treating the supplied
errors as sensitivity scales. They do not calibrate those errors
or imply a single fixed source across windows.

With just a .075 separation ignoring the errors, July 12 gave 302
cues, 48 ambiguous histories, 21 missing and four early cue targets.
Of 277 scores, 69 improved, 105.329 → 131.379 ms. July 13 still
had no cue. Rotating angle and error together by a quarter, half
and three quarters of each event gave 43, 50 and 44 primary targets.
The true count beat each rotation, but many apparent pairs can
survive broken alignment.

## Challenges added after the score

- No scored cue had A and B gaps agreeing within 20 ms, a simple
  fixed reflection check. Missed detections, moving paths and
  echoes with different predecessors remain possible. Requiring
  separation above 1.5 times the errors left 2/9 wins and 26.54 ms
  mean harm.
- Reserving all five marks of each accepted case in issue order
  left 4/17 wins and 43.37 ms mean harm. Even if all four missing
  targets favored extension, each can save at most the distance
  between forecasts. Their combined limit is 208.6 ms against
  1,889.5 ms lost on known targets.
- Long gaps give more room for A. Match within the event to the
  closest previous-gap length within 25 ms and B2 angle within
  .025, breaking ties by proximity in time. Among 38 matches with
  23 distinct controls the extension hurt by 24.54 ms with the cue
  and 28.69 ms without it. The smaller penalty still loses to B's
  own interval. Control reuse limits this comparison.
- A common extension anywhere from zero to 10% did best at zero.
  The sum of absolute errors is piecewise linear, so checking both
  ends and every point where a forecast equals its target suffices.

The [separate recount](../../experiments/mariana_check.py) reads
channel 2 through data frames, uses pairwise arrays for links and
an interval intersection search for the angular bound. All 6,530
target rows across controls and sensitivity runs agreed. The two
channels describe the same detections.

Platform motion, propagation time and missed clicks could make a
single source look like two. The decisive next test needs direct
paths to two identified animals on several dates and evidence that
A arrived before B's next action. No listener finding changes.
