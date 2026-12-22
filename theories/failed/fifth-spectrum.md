# Can the change in a click's spectrum identify its recording on another tag?

@weals-theater with OpenAI Codex · [#517](https://github.com/DenisSergeevitch/whales2human/pull/517) · 21 December 2026 · [Plan](https://github.com/weals-theater/whales2human/blob/d13a05dd06574c6ed8aa02f35414ed147a0ee400/experiments/fifth-spectrum-plan.md) · [Replay](../../experiments/README.md#fifth-spectrum)

**Retire this ranking rule.** In the only window with enough cases,
the change from the first four clicks to the fifth ranked the timing
match first **0 times in 10**. Using the fifth spectrum alone got two
first choices right. A second window had only three usable links.

## Why compare changes?

[Earlier work](sensor-shape.md) found that the same click could look
very different on two tags. A stable recording filter could leave a
shared spectral change within the series. [T-215](spectral-change.md#can-two-tags-match-the-same-event)
already tested that idea on these recordings. Changes between clicks
one, two and three favored the timing links over a swap in three of
four role-selected pairs. Without roles, both the original and reversed
order won six of ten. Here we compare a fifth click against the opening
mean, rank all candidates in a window without roles and withhold both
endings from linkage. In either test, angle, echoes, clipping or
overlap could change which pulse each device captures.

[#513](https://github.com/DenisSergeevitch/whales2human/pull/513)
checked **timing** in the S01 tables. Here we test a different cue on
[S04 audio and worksheets](../../SOURCES.md#s04-may-recordings) from
Gubnitsky et al. and DSWP. One previously examined day, 20 May 2018.
No training or independent validation.

After both fifth marks, rank all B candidates in the same file
for each A. Hide timing and role from the ranking. A and B are
devices. Reference pairs come from the first four marks only.
They might be wrong. This test cannot identify an animal or a reply.

- Seven sheets, 177 series, 176 with at least four increasing marks.
  Comparing all a with all b files gave 24 mutually unique pairs.
  Each of the first three gap differences had to be at most 2 ms.
  All 24 offsets fell within 15 ms of the median of the other links
  in their file pair. We never required equal click counts.
- Files a15/b19 had eleven links. A fifth mark on a15 row 17 missed
  the required peak to background ratio (1.605 against 3), leaving ten.
  Files a16/b21 had thirteen links. Ten lacked a fifth mark on both
  sheets. The other three passed signal checks. No other files linked.
- Use [T-202's spectrum](../../experiments/sensor-shape-plan.md)
  around the largest absolute deviation from the local mean within
  ±2 ms of each mark. Times round to the nearest sample, ties to even.
  Use the earliest tied peak. Subtract the mean log spectral shape of
  the first four clicks from the fifth on each tag. Compare by Euclidean
  distance. One point for each competing B farther away than the
  reference B, half for ties. Ten queries with nine rivals each give
  90 comparisons on the same ten links.

## A weak ranking despite beating the time shifts

| Cue | Reference beats rival | Reference first |
| --- | ---: | ---: |
| Change | 49/90 (0.544) | 0/10 |
| Fifth alone | 53/90 (0.589) | 2/10 |
| Opening mean | 52/90 (0.578) | 1/10 |

The change cleared the 95th percentile of nine nonzero rotations of
the B answers (0.533). These dependent rotations give a descriptive
comparison. It missed both the 0.60 floor and the required 0.05 lead
over each baseline. We required two windows with at least five links
each. One failed outright and the other abstained. No estimate across
encounters is possible.

- For a15 rows 2, 3, 5, 4, 6, 7, 10, 12, 13 and 18 in time order, the
  reference ranks were 3, 2, 8, 8, 3, 3, 4, 10, 2 and 8. For row 2
  both simple rules ranked the match first. It passed both the clipping
  and overlap checks.
- Reverse direction gave 0.600 vs 0.611 and 0.633. A 2 ms taper gave
  0.567 vs 0.600 and 0.578. Dropping one link at a time gave 0.514–0.569
  for change. Dropping the disputed 12/11 alone gave 0.556.
- Six of ten links reached absolute amplitude 0.999 in at least one
  3.5 ms window. Two links overlapped, one also flagged for clipping.
  Excluding their union leaves three, below the floor. This screen
  cannot exclude unmarked interference.

## A nearby pulse counted as background

[One substitution planned after the failure](https://github.com/weals-theater/whales2human/commit/f61c1db2fda9c19b853b8cf8d92bd0afecc58484).
The last-ranked 12/11 link is the [case flagged in #485](https://github.com/yes-i-like-pina-coladas/whales2human/blob/9564346e8c6ec857cbf2286dab822743684c5c48/experiments/receiver-wave-review.md).
Replace only the B19 fifth center at sample 8,114,447 with their
alternative 8,113,520. An initial implementation passed five marks to
a reader expecting four and produced no comparison. Replaying from
the four-mark links fixed this. The signal check then **abstained**
on the proposed center. No alternative ranks were scored.

[Background check planned after that abstention](https://github.com/weals-theater/whales2human/commit/4a867a0ed73317deb59428f22c8c775f19581526).
The amplitude criterion divides the peak by the standard deviation
from 20 to 5 ms before the center. The original ratio was 3.555.
At the alternative it was 2.358. The marked pulse from row 10 at
135.2068333 s falls 18.5 ms before the alternative. The 121 samples
within ±1 ms of that time contribute **90.43%** of the 900 background
samples' sum of squares around their mean. Only 46 of 780 sliding
blocks of that length carried at least that share. These blocks heavily
overlap. At the published center that row 10 interval lies entirely
outside the background. The proposed pulse itself then falls inside.

The quality check depends on neighboring sounds. Rejecting the proposed
mark cannot tell us which arrival was direct. No samples were removed
to force a comparison. A second implementation checked the ranks with
direct Fourier sums and the background fractions with integer samples.
It reproduced both the failure and abstention. For a fresh test, obtain
unclipped synchronized views with independent source and path labels,
and measure background away from known pulses on both devices.

## How often did another mark change the filter decision?

[Additional plan after B19](https://github.com/weals-theater/whales2human/commit/ca1a82e4b8f766bba7016489c85c213060891be5).
Test the **same input filter** on the other 23 [S04](../../SOURCES.md#s04-may-recordings)
recordings, at every annotated click. No B19 or other ranking files.
[#283](https://github.com/DenisSergeevitch/whales2human/pull/283)
searched for a continuation. Here we already know the target time.
We keep its peak fixed and change only the background estimate.

Of 3,952 marks, eight had another mark within 2 ms. No incomplete
windows or exact duplicate 25 ms windows remained. The original
check passed 2,974 of 2,991 targets on May 20 and 952 of 953 on May
23. We counted an exposure when exactly one mark in the background
came from a different row, with no other mark there and room for
the entire 121-sample interval around it. On May 20 eight clips
had 34 such targets. May 23 had none.

**Three of 34** changed from fail to pass when we removed that
interval from the background and recomputed its standard deviation.
None changed the other way. Across all 780 deletions of the same
length per target, 329 of 26,520 changed from fail to pass. These
are repeated computations on the same 34 targets. The improvement
was **7.58 percentage points** (8.82% vs 1.24%), below the planned
ten. No location of a single deletion could recover the other four
failures. The effect missed the threshold on the only qualifying date.

| sw140b clip | Target row and click | Neighbor row and click | Deletions recovering target / 780 |
| --- | --- | --- | ---: |
| 25 | 17, 4 | 16, 6 | 94 |
| 27 | 6, 1 | 5, 3 | 126 |
| 27 | 81, 2 | 80, 3 | 109 |

Click 1 is worksheet column 5. The four unchanged failures were
clip 13 rows 9 and 13, clip 27 row 71 and clip 36 row 17. No two
exposed 25 ms windows overlapped. Moving the deletion center by
±0.2 ms kept the three recoveries (one abstention at +0.2 ms).
Dropping any exposed clip left gains of 3.03–9.21 points. Dropping
clip 27 left just one recovery in 29 targets. A separate integer
calculation and direct recomputation of all retained windows agreed.

The three decisions depend on how we measure background. They do
not establish that the peak came from the intended source. This is
a filter check on marked events only. It cannot count missed
unmarked calls or validate a corrected spectrum.
