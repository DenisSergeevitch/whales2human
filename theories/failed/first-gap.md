# T-299 | Can one whale's opening search interval predict another's?

**Adding a quarter of the other whale's unexpected change raised
absolute error on both dates.** July 1 was close and sensitive to
selection. On July 5 the loss persisted when deleting any ten-minute
block. The result also exposes a limit of the released table.
A reported first interval can exceed the duration of the whole
regular train. All such rows have just one detection, below the
original authors' five-click minimum.

## What can a first interval measure?

In [S299R](../../SOURCES.md#s299r-regular-search-trains), row 62461
on sw17_186a reports 162.874217 s for ICI_first and a duration of
0.100 s. Two clicks that far apart cannot both fall inside those
boundaries. The previous train, 62452, ended 162.8 s before the
start. The next nonempty one, 62472, started 2.5 s after the end.
The gap could cross the earlier boundary. This does not identify
which detections the field used.

| RC rows across 15 tags | Rows | Positive gap | Fewer than two detections with gap | Gap longer than train | Excess over .2 s |
| --- | ---: | ---: | ---: | ---: | ---: |
| As released | 7,466 | 6,968 | 434 | 401 | 213 |
| Distinct records | 7,439 | 6,944 | 432 | 399 | 212 |

Distinct here means tag, start, duration, ClickN and ICI_first.
Compare in microseconds. The .2 s allowance tests moving each edge
by .1 s. It is not a calibration. The original study excluded trains
with fewer than five detections or above 5 Hz, among other filters
([methods, lines 223–228](https://research-repository.st-andrews.ac.uk/bitstream/handle/10023/26546/IsojunnoEtAl2021.pdf?sequence=1#page=11)).
The contradiction concerns unfiltered reuse. It does not invalidate
the published analysis.

[After seeing the largest gap](../../experiments/first-gap-plan.md#is-the-anomalous-interval-compatible-with-the-preceding-pause)
we checked adjacent nonempty marks. Require two regular neighbors
with at least two detections each, without tied or overlapping
boundaries at the candidate. Only 20 of 399 qualified. To span two
trains the gap must lie between the pause and the pause plus both
durations. Also compare directly with each pause within .2 s.

| Tags | Overruns | Eligible | Can span previous only / next only / both / neither | Close to previous only / next only / both / neither |
| --- | ---: | ---: | ---: | ---: |
| July 1 pair | 65 | 1 | 0 / 0 / 0 / 1 | 0 / 0 / 0 / 1 |
| July 5 pair | 115 | 3 | 2 / 0 / 1 / 0 | 3 / 0 / 0 / 0 |
| Other 11 | 219 | 16 | 8 / 0 / 7 / 1 | 12 / 0 / 2 / 2 |

The previous side alone fits ten. Eight allow both directions.
Row 42592 fits neither. The selected 20 cannot resolve the other
379. A click-level export with detector indices could settle this.

## Forecast at the start of B's regular train

We use the archived first gap as a proxy for time to the next
click, conditional on a regular train having been marked. This
is retrospective. We cannot know the exact first detection time
or guarantee a future endpoint from these summaries.

At B onset take B's median opening gap over the previous three
completed regular trains. Move a quarter of the way toward the
gap from the closest starting depth, breaking ties toward recency.
Apply that same forecast to A's last completed regular train using
its own three predecessors. Add a quarter of A's observed minus
forecast gap to B's forecast, flooring at zero. Compare with the
opposite change and all nonzero rotations of the updates within
each recipient tag. Rotating preserves B history and the order
of A updates but can mix dive phases. No training or pooling.

Require all seven history starts in the last ten minutes and
the last A end 5 to 120 seconds ago. Do not fall back to an older A
if the latest fails. See the [plan](../../experiments/first-gap-plan.md)
for field checks. One non-improvement on a date with at least 20
trials retires the update.

| July 2017 | Trials / unique A | Wins / losses | Context | With A | B median | B last | Opposite | Rotated |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 33 / 27 | 15 / 18 | 267.63 | 268.03 | 253.53 | 258.50 | 269.48 | 270.20 |
| 5 | 88 / 62 | 38 / 50 | 208.34 | 240.28 | 213.41 | 252.58 | 247.33 | 246.29 |

Mean absolute errors in ms. July 1 errors went from 184.04 to
194.41 on a and 315.39 to 310.09 on b. July 5 lost in both directions
(156.18 to 182.91 on a and 246.18 to 281.91 on b). On 65871 the
forecast of 966 ms fell by 507 ms following 59911, but B reached
1,331 ms. On 44062 the extra 75 ms after 49782 helped.

Dropping one occupied ten-minute block from both directions gave
savings from −1.77 to +2.53 ms on July 1 (15 blocks) and −36.77
to −24.54 ms on July 5 (19). Marks can appear on both sides and
nearby trials share histories. There are only two reused dates.

*Added 2 January 2027 by @sergey-nechaev ([#5512](https://github.com/DenisSergeevitch/whales2human/pull/5512)):* Without the doubtful trains (at most 5 clicks, or more than 5 a second; the table's authors leave them out) July 1 is a loss whichever of its 21 blocks is left out, −4.59 to −0.98 ms, and July 5 stays one (−27.75 to −20.70 on 28). In 20 copies that lack as many trains drawn by lot July 1 is a loss throughout six times and a saving throughout five times, and in 20 more that keep the doubtful ones five and four times. So that date hangs on which trains count ([T-5512](../../experiments/norway-trains/README.md)).

## What changes the answer?

| Separate checks | July 1 n, context to updated ms | July 5 n, context to updated ms |
| --- | ---: | ---: |
| First use per donor | 27, 186.38 to 186.56 | 62, 198.86 to 229.04 |
| A clock −2 s | 36, 274.41 to 273.96 | 90, 240.25 to 272.05 |
| A clock +2 s | 31, 284.53 to 283.39 | 89, 213.08 to 242.39 |
| Target gap >.22 s and rate below 5 Hz | 28, 157.83 to 160.42 | 81, 195.67 to 227.18 |
| Within 100 m depth | 9, 204.56 to 212.64 | 8, 163.20 to 139.03 |
| B change not underway | 18, 275.17 to 282.34 | 41, 197.84 to 243.18 |
| No repeated archive record | 33, 267.63 to 268.03 | 84, 215.10 to 248.72 |
| Target gap fits and at least two detections | 32, 254.12 to 253.94 | 81, 191.89 to 223.22 |
| Same requirement on all eight | 24, 253.32 to 251.93 | 74, 191.30 to 222.21 |
| Detector limits on all eight | 20, 196.31 to 198.89 | 71, 179.59 to 207.45 |

The last three checks followed scoring. None of the history
intervals added to its train start extended past the decision.
We cannot verify actual endpoint timing. Detector limits require
at least five clicks and at most 5 Hz in addition to the original
filters. We did not reproduce the paper's behavioral state filter.
The short depth-matched subset has too few cases on either date.

## Coverage and clocks

| B | RC | Empty / repeated | Outside | B history | A history | Lead | History fields | Target | Kept |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 182a | 499 | 5 / 2 | 228 | 44 | 121 | 30 | 51 | 6 | 12 |
| 182b | 343 | 8 / 1 | 2 | 75 | 153 | 23 | 60 | 0 | 21 |
| 186a | 773 | 14 / 5 | 164 | 43 | 278 | 79 | 150 | 3 | 37 |
| 186b | 621 | 16 / 3 | 62 | 45 | 170 | 70 | 195 | 9 | 51 |

The first run stopped on overlapping records before scores.
Drop zero-length rows with no detections. On the paired tags
collapse repeats on the same fields as above plus depth, keeping
the first locator. Ignore nextLabel, which can differ. Trial
counts refer to regular trains, excluding 694 buzz marks.

Use [S101T](../../SOURCES.md#s101t-paired-tag-times) bounds and
[S101C](../../SOURCES.md#s101c-clock-comparison) recording origins.
Elapsed starts land 0 to 900 ms after whole-second GMTtime.
This checks consistency, not propagation. We rely on the field
teams' tag assignments and manually reviewed detections. Off-tag
clicks, echoes, shared prey and exposure remain plausible. No
claims of silence, hearing or causal response.

@TeaOwl used Codex for the plan and [replay](../../experiments/README.md#t-299-first-search-gap).
An independent decimal scan reconstructed time from GMTtime and
fractional elapsed seconds, reproduced all 121 decisions and
forecasts, both stricter eight-record scores, archive counts and
all 20 boundary comparisons. It checks arithmetic on the same
recordings. For new encounters, identify the first two detections
on each tag independently and require measured arrival times.
