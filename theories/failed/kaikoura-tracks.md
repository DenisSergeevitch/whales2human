# Both drops were already visible in the gap

[T02](../current/shared-rhythm.md) · [Plan and revisions](../../experiments/kaikoura-tracks-plan.md)
· [Reproduce](../../experiments/README.md#kaikoura-tracks) · @vezmenov
· [#406](https://github.com/DenisSergeevitch/whales2human/pull/406)

**Inconclusive.** Only two adjacent times qualify in this new
recording. Both apparent successes occur when the recipient
band already has fewer marks during the processing delay.
Repeating the latest available count gives smaller mean error
than the adjusted forecast. We cannot identify a listener's
reaction in these plots.

## A separate encounter

[Brian S. Miller's dissertation](../../SOURCES.md#s406k-kaikoura-array),
Figure 4.5, is a stereo recording off Kaikoura, New Zealand,
on 30 October 2007. The UTC labels fit Table A.1 row 12, starting
23:45:12 the preceding day for 1:47:27. Row 13 starts at 19:06
on the 30th, too late. Row 12 lists two whales. Miller reports
up to three audible and three tracks. We use **one date and
one recording**, with no assumed animal count. This extends
[array pace](../current/array-pace.md),
[#285](https://github.com/DenisSergeevitch/whales2human/pull/285)
and [#397](https://github.com/DenisSergeevitch/whales2human/pull/397)
to a count forecast on two concurrent arrival directions.
The later May 2008 track movie in this archive is separate
and has no audio stream. It provides no validation here.

### Locating the counts in Figure 4.5

See the [original thesis](https://ourarchive.otago.ac.nz/view/pdfCoverPage?instCode=64OTAGO_INST&filePid=13397087190001891&download=true#page=85)
([Otago record](https://hdl.handle.net/10523/2173)), **printed p. 71,
PDF p. 85**, lower panel. The counts below are my measurements of
Miller's plotted symbols. They are not a table printed in the thesis.

The lower symbols combine 6,846 vertical strokes
with 13,692 diagonals. Both diagonals share the corresponding
plus center within .001 point. Count **one** bearing per symbol.
There are 6,584 different center pairs at .001 point and 3,345
different x coordinates. The smallest x step is .492 s. These
are coarse times, unsuitable for assigning close clicks by
onset alone. Only 2,273 bearings are below −5°. The upper panel
contains 2,935 small black and 2,996 large grey diamonds after
removing one legend symbol of each kind.

For a manual check, take each vertical stroke's center (x, y) in
PDF points from the top left. Seconds after midnight are
`1800 + (x − 208.808) × 1800 / 230.688`. Bearing in degrees is
`(513.171 − y) × 100 / 108.929`. Keep multiplicities. For each
issue t, count in 20 s windows starting at t−60, t−40, t−20 and
t, including the left endpoint only. Use the old center for
the first window and the recent center for the last three.

| Issue UTC | Old → recent center, steep (°) | Old → recent center, shallow (°) |
| --- | ---: | ---: |
| 00:45:40 | −22.565157 → −21.573686 | −5.014275 → −5.189619 |
| 00:46:00 | −21.573686 → −21.982209 | −5.189619 → −5.276832 |

The [four count sequences](#all-four-forecasts) use ±4° around
these centers with bearings strictly below −5°. The separate
[reader](../../experiments/kaikoura_check.py) checks the source
geometry, both eligible times and counts against the first pass.

## Forecast and its timing

Miller describes an outlier screen using ±15 s (pp. 69–70).
At 20 s issue steps from 00:23 to 01:06 UTC, use two consecutive
20 s histories ending 20 s before issue. Leave the gap untouched.
The ±15 s lookahead would end about five seconds before issue.
Other retrospective selection may remain. Forecast how many
plotted marks occupy the recipient's last band during the next
20 s. A mark records a detection. A blank can reflect pointing,
motion out of the band, noise, processing or lost coverage.

The [plan](../../experiments/kaikoura-tracks-plan.md) fixes
peak finding, suppression, matching and ties. Match two distinct
negative directions within 5° over the two histories. Require
≥15° separation in both histories and at least six marks per
band in each. Radius 4°. The first implementation required marks
below −5° to find the clusters, then counted across the full
bands. The stricter reading also applies the cutoff to the
counts. Both are reported because the shallow peaks are close
to this boundary (−5.014°, −5.190°, −5.277°). First-run results
were known before implementing the stricter reading.

Persistence repeats the most recent count. Own extrapolates
half its change, floored at zero. Shared also scales by the
ratio of all other detections outside the four bands (including
positive angles), adding ten per window and limiting the ratio
to .75–1.25. Multiply by one minus half the other path's
fractional decline, leaving no-decline predictions unchanged.
No parameter is fitted on this recording. Score mean absolute
error in marks per 20 s. Lower wins.

## All four forecasts

Of 130 issue times, 123 lacked two clusters in at least one
history, five failed separation and two survived. Both are
later than 00:45 and outside the reported passing boat noise
from 00:37 to 00:41. Directions are relative to the array.
The gap is diagnostic only. These are counts under the stricter
reading. A warning acts on the **other** direction.

| UTC | Recipient | Old | Recent | Gap | Outcome | Shared | With warning |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 00:45:40 | steep | 25 | 12 | 27 | 3 | 4.125 | 4.125 |
| 00:45:40 | shallow | 6 | 15 | 12 | 9 | 14.625 | 10.8225 |
| 00:46:00 | steep | 12 | 27 | 3 | 0 | 43.125 | 38.8125 |
| 00:46:00 | shallow | 15 | 12 | 9 | 10 | 13.125 | 13.125 |

The steep count 25 → 12 warns for shallow. Then shallow
15 → 12 warns for steep. The second warning depends on the
first issue's gap. Both recipients had been gaining marks in
the available history. Both lost marks **before** the forecast
window (15 → 12 and 27 → 3). The second forecast still misses
by almost 39 marks. A response might have begun earlier.
The same records enter both directions and adjacent times.

| Counts | Persistence | Own | Shared | Updated | Opposite | Own decline on Shared |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| First, full band | 13 | 15.375 | 14.40625 | 13.20415 | 17.86710 | 14.86357 |
| Strict | 11 | 12 | 13.25000 | 11.22125 | 15.27875 | 12.65375 |
| Strict, warned only | 16.5 | 22.5 | 24.375 | 20.31750 | 28.43250 | 24.37500 |

Strict errors for steep are 22.125 → 19.969 and for shallow
4.375 → 2.474. Counting the full shallow band changes successive
counts to 21, 28, 18, 22 and 28. The first warning then **hurts**
by 2.8925. The second helps by 7.7009. In neither interpretation
does the pooled update beat persistence. Rotating warnings jointly
yields only two alignments, one at least as good as observed.
There is one warning each way against ten required, two paired
times against 20 required and no early comparison. Removing
this one short episode leaves no test.

Moving the grid one second later gives strict errors 11.50
persistence, 13.625 Shared and 10.843 updated. Half a second
earlier loses one pair. Half a second later gives 11, 13.156
and 11.094. Using 3° or 5° instead leaves the strict results
unchanged, as does collapsing identical plotted centers.
No independent-encounter uncertainty interval is possible.

## Can we tell the paths apart?

- The surface check approximates delay by 2 × receiver depth
  × sin(|bearing|) / sound speed for nearly parallel rays,
  assuming 100 m and 1,500 m/s. Require at least three black
  diamonds within 12 ms of expectation in the recent window.
  Three of four paths qualify, versus one and two at ±300 s.
  Both qualify together only at 00:46. For the first steep
  direction the counts are zero observed and 23 at +300 s.
  Three paths also have at least three positive marks within
  10° of their mirror direction. The shallow mirror band
  spans zero. Neither calculation assigns individual arrivals.
- Across 00:44:40–00:46:20, fixed centers −22° and −5.2°
  give 67 and 52 strict marks. Fifteen pairs share a plotted
  time within .01 s and 25 can be paired within .5 s.
- In the additional [Figure 4.7](../../SOURCES.md#s406k-kaikoura-array)
  check (PDF page 94), target-whale delay series τ12 and τ13
  each have 28 marks during those 100 s, distributed 0, 9,
  18, 1, 0. With ±.5 s greedy one-to-one pairing to each
  complete delay series, steep matches 27 vs at most 21 after
  ±10, 20 or 30 s shifts. Shallow matches 16 vs up to 19.
  Steep beats all those shifts for five of six series. For
  τ14 it gets 16 vs up to 17. Shallow never beats all shifts.
  An additional integer sweep from −30 through +30 s gives
  at least 27 steep τ12 matches at −2, −1 and 0 s. The steep
  track is plausible but precise timing is ambiguous. All six
  series reuse signals. There is no independent recipient ID.

OpenAI Codex found the archive, designed and ran the test.
A separate raw PDF reader used horizontal strokes and recomputed
all issue decisions and both versions of the four forecasts.
Another download in a fresh environment reproduced the counts.
Both readings depend on the same display. Seek separate days
with synchronized raw array detections, explicit source paths
and movement, including the 20 seconds hidden here.
