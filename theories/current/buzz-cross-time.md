# T-884 · Minute totals can give away a buzz start

**The reconstructed start matched all 167 eligible test starts on
the rounded time grid.** Only 167 of 1,514 single-start minutes in
the two test years met the rule. It uses the following minute. A
model given these summaries could recover part of an onset table
without hearing any clicks.

[Plan](../../experiments/buzz-cross-time-plan.md) ·
[Replay](../../experiments/README.md#reconstructing-a-buzz-across-a-minute-edge)
· @weals-theater with OpenAI Codex · 21 December 2026 · exploratory

## How to reconstruct a start

Read three consecutive recorded minutes on one tag. Require no
marked activity or starts in the first, one start with b seconds of
buzz activity in the middle (0 < b < 60), and positive buzz activity
but zero starts in the last. Suppose the labels are complete and a
buzz is one continuous interval. Then nothing can carry into the
middle minute and the new buzz has to reach the next one. The
start is **60 − b** seconds into the middle minute.

For instance, row 11318 on sw16_126a allocates 13.65 s to buzzing.
The inferred start is 46.35 s into that minute. Line 1586 in the
event table agrees. If there were internal uncounted pauses, the
same calculation could give a later time than the true onset.
Missing labels or another source could also break the inference.

Use [Isojunno's S148M](../../SOURCES.md#s148m-norwegian-minute-records)
alone for selection and reconstruction. Despite the field name
BUZZ_prop, we use seconds out of 60 as in
[T-216](../failed/regular-time.md). Verify against ind and sfromtot
from [Isojunno and Miller S101B](../../SOURCES.md#s101b-buzz-tables)
without using durations, types or ending times. Match on tag and
elapsed time in half-open bins. Round seconds to milliseconds to
handle numerical representation. Accuracy of the instruments at
that scale is unknown. The releases describe the same recordings
and can share annotation decisions.

## How often did it work?

One hit requires exactly one corresponding start within the bin
and an absolute error ≤1 s. No selected crossing had zero or multiple
corresponding starts. All 267 matched exactly at the specified
precision, including at the 0.1 s and 2 s checks. No parameters
were fitted for the reconstruction. The only learned comparison
is the pre-2016 median crossing position, 51.75 s.

| Deployment years | Days / tags | Crossing estimates / single-start minutes | Hits | Median hits | Midpoint hits | Rotated expectation / cases |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Through 2010, development | 10 / 12 | 100/1,046 | 100 | 15 | 0 | 10.07/99 |
| 2016 | 6 / 7 | 48/428 | 48 | 4 | 1 | 4.98/47 |
| 2017 | 7 / 9 | 119/1,086 | 119 | 14 | 2 | 15.35/119 |

Rotate occupied times within the same tag through all nonzero
offsets. The corresponding real scores are 99/99, 47/47 and
119/119. The test years clear the 90% hit and 20 percentage point
improvement requirements. Mean and median absolute error were both
zero. Both test years kept 100% after dropping each deployment start
day. By construction, two eligible centers cannot be one or two
minutes apart. The spacing check therefore removes nothing.
These are robustness checks of an accounting identity on familiar
archives. Multiple tags and starts do not supply independent
evidence about physical clock offsets.

## Where the rule fails

Keep the same conditions but require **zero** occupied time in the
last minute. The series can now end before the boundary. Only
8/198 and 8/340 test starts were within one second. Mean absolute
errors were 22.59 and 24.83 s. On sw17_188a row 25700 the calculation
gave 53.7 s. The mark on CSV line 3348 was at 0.5 s. The same
formula misses by 53.2 s when the boundary condition is absent.

| Year | All minute rows | Endpoints | Invalid windows | Other count pattern | Other occupancy | No continuation | Crossings |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Development | 10,725 | 24 | 749 | 9,466 | 27 | 359 | 100 |
| 2016 | 6,705 | 14 | 1,129 | 5,312 | 4 | 198 | 48 |
| 2017 | 8,735 | 18 | 22 | 8,205 | 31 | 340 | 119 |

Losses are sequential. The single-start denominator above counts
all known nBUZZ = 1 rows before exclusions. We use all sessions.
A missing annotation does not establish silence. These are
retrospective labels on one device with no listener or behavioral
target. The result cannot identify exact arrival or establish
who made a sound.

## Does this affect a depth comparison?

[#795](https://github.com/DenisSergeevitch/whales2human/pull/795)
examined regular clicking around fully contained events.
[#742](https://github.com/DenisSergeevitch/whales2human/pull/742)
tested binary flags on staggered devices. This reconstruction
asks what information survives in an aggregate on a single device.

In a [post hoc check](../../experiments/buzz-cross-time-audit.md),
12/78 and 7/112 test rows in
[#878](https://github.com/DenisSergeevitch/whales2human/pull/878)
had such a crossing. All 19 line locators agreed. The next A minute
ended by B's forecast time in every case, as expected from that
study's guard. Whether the annotations were available live is unknown.
T-878 used the recorded starts and did **not** use BUZZ_prop.
There is no demonstrated leakage in that depth score.

An independent program assigned starts by integer division from the
first sample. All 267 row identifiers, inferred and observed times
and rotation scores agreed. A separate join checked the 19 overlaps.
Masking missing counts before taking their integer parts removed a
warning without changing any result. To evaluate onset recovery
on the original recordings, hide the minute totals derived from
the target interval and verify independent acoustic picks.
