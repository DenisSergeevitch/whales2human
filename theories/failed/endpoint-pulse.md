# T-657 · Which pulse began the series?

Given the first and last pulse in unknown order, the pulse with
more rapid variation was first in **75 of 131** marked series on
23 May. Choosing the louder pulse got 77 right. On 20 May, two
recorders gave opposite shape decisions in seven of 12 candidate
matches. Retire the preference for this shape cue.

[Plan](../../experiments/endpoint-pulse-plan.md) ·
[Training signs](../../experiments/endpoint-pulse-signs.md) ·
[Replay](../../experiments/README.md#two-endpoint-pulses) ·
[Gubnitsky et al., S04](../../SOURCES.md#s04-may-recordings)

## A within-row test

[#607](https://github.com/DenisSergeevitch/whales2human/pull/607)
and [#635](https://github.com/DenisSergeevitch/whales2human/pull/635)
used the gaps. Here, once the last marked click plus 3 ms is available,
give the shape rule two normalized snippets without gaps, times or
levels. The worksheet already supplied both endpoints. We do not
locate a boundary or identify a caller. Related tests classified
[onset roles](https://github.com/DenisSergeevitch/whales2human/pull/589)
and [matched four clicks between tags](https://github.com/DenisSergeevitch/whales2human/pull/603).

At 60 kHz center each pulse at the largest absolute deviation from
its local mean within ±2 ms. Level is this deviation. For the 121
demeaned samples within ±1 ms, divide the sum of squared adjacent
differences by the sum of squares. Higher values mean more rapid
variation. Multiplying the waveform by a constant leaves the ratio
unchanged. Clipping or noise can still change it.

On the 27 launch sheets require five marks or more. Remove both
members of same-day cross-file matches of equal length with each
gap within 2 ms. For first, second, penultimate and last marks
require all other marks more than 6 ms away, audio from −20 to
+3 ms and nonzero pulses. Of 586 rows on 20 May, 87 were short,
five matched across files and 12 had nearby marks. Of 172 rows on
23 May only the 41 short rows were excluded.

Choose the majority direction on 20 May only. Freeze larger first
for both shape and level. Apply the shape direction also to the
second vs penultimate pair to check for a gradual change. Ties within
1e−9 score half. Both days were previously used by other tests.

| Rows | N | Shape | Level | Interior shape |
| --- | ---: | ---: | ---: | ---: |
| 20 May 2018, training | 482 | 302 | 309 | 286 |
| 23 May 2018, test | 131 | 75 | 77 | 56 |
| Test, exactly five clicks | 102 | 59 | 59 | 45 |
| Test, no other row overlaps | 102 | 62 | 62 | 48 |
| Test, endpoints within 3 dB | 123 | 70 | 71 | 51 |
| Test, clean | 29 | 16 | 20 | 15 |

Rows in the last four lines can overlap. Clean requires no sample
at or above .999 full scale in absolute value within ±3 ms of all
four marks and each peak at least five times its pre-mark noise
SD (−20 to −5 ms).

The test cleared the 50-row, three-file minimum. Shape at 57.25%
missed 60% and lost to level. From clips 1 to 9 on sw143a the
shape scores were 2/8, 12/18, 18/24, 4/6, 11/14, 2/7, 19/28, 7/21
and 0/5. Omitting one file gives 53.27% to 61.82% and reverses
the shape vs level ordering when omitting clip 1, 8 or 9. Every
test row came from one recorder on one date. The interior comparison
also changes the time between pulses, so it cannot isolate the effect
of position.

## Could another receiver change the choice?

Separately use the seven files in the
[T-202 check](sensor-shape.md). Link equal-length rows across
receivers with all gaps within 2 ms and require a unique partner
both ways before the signal screen. Twelve candidates survived.
All were from two shared file pairs on **20 May**, outside the test.
Nine came from sw140a 15 and sw140b 19, three from sw140a 16 and
sw140b 21. The second receiver reversed the shape decision seven
times and level twice. Among five pairs clean on both sides, three
shape decisions reversed. In the first file pair, a row 6 favored
the last mark by shape and b row 6 favored the first, both favoring
the first by level.

[Post hoc comparison](../../experiments/endpoint-pulse-pairs.md).
Reassign second-receiver partners within each file pair. Among
9! × 3! = 2,177,280 reorders, shape reversed 5.89 times on average.
1,008,000 gave at least seven and 1,975,680 at most seven. Level
reversed 5.33 times on average. All gave at least two, with 103,680
at most two. These controls preserve sign counts but destroy timing
matches and order. They are descriptive. Seven reversals need no
special explanation from the pairing.

An independent libsndfile replay using the lag-one product identity
for difference energy and combinatorial counts verified all 613
launch decisions per method, filters, 12 paired decisions and both
reorder distributions. This checks arithmetic on the same recordings.

Matching gaps can link different calls. A source, echo, recording
path or selection of marked peaks may change apparent direction.
On new days, use synchronized recordings with independent labels
and gain checks to test for a consistent effect on both receivers.
No listener or behavioral claim follows.
