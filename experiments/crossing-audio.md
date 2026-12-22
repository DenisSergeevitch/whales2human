# One available table match and twelve controls · T-628

**Two strong peaks are visible. Their separation did not reproduce
the marked 3.050 ms on both channels within .10 ms.** The left peak
gap was 3.125 ms and the right 3.2417 ms. Neither masked estimate
settled the internal pulse period. The evidence leaves interference
and ordinary pulse repetition open.

[Original result](../theories/failed/marker-crossing.md) ·
[Protocol before measurement](https://github.com/weals-theater/whales2human/commit/863625465b199a86e3eec46d6acc9a7a6ad654c1)
· [Masked output record before joining](https://github.com/weals-theater/whales2human/commit/5b117f4b72aa5ddf5c012a659ec9570d6cbae1e4)
· [Replay](README.md#stereo-check-of-a-competing-gap)

## What was measured?

The S19A table lists an internal interval of **3.141667 ms** on
the first click of line 80. Its difference from the **3.050 ms**
to the next competing mark is .091667 ms. The corresponding isolated
click in the same coda has 3.191667 ms in the table. These are
three different quantities. The first two passed the original
table-matching rule. The sound check asks if we can independently
recover this separation and the within-click period.

Use [Paradise et al.'s S07](../SOURCES.md#s07-wham-clips) from the
Dominica Sperm Whale Project, the actual stereo PCM recordings
released as excerpts. These lack a verified absolute sample map
back to the continuous deployment. Of 70 close/isolated pairs, one
of 17 table matches and 12 of 53 other cases had uniquely matched
crops. The other 16 and 41 remain unscored. All 13 come from
sw061b on 2 March 2015. This is one recording date, selected for
availability. The 12 controls are defined by the table, not known
examples of interference-free sound.

We assumed half a second of padding, checked unique durations and
two blocks of common audio away from marked clicks, then verified
identical PCM throughout **26 of 26** full analysis windows after
alignment. Nine offset corrections were zero and four were one frame
in magnitude. The two copies of line 80 (1283.wav and 1271.wav)
give one observation. The two channels are on the same device.
Agreement of copies checks the relative placement only.

## Does the timing agree?

Peak times use local energy maxima, not exact sound onsets. At
120 kHz the tolerance is 12 frames. On line 80 the measured gaps
were 375 and 389 frames versus 366 predicted, errors of +9 and
+23. The channels differ by 14 frames. Narrowing or widening the
search gave the same two results. Changing the passband to
2–20 kHz yielded 379 and 380 frames. Even there both missed by
at least one frame beyond tolerance. This is close to the boundary.

| S19A line | Marked gap, ms | Left, ms | Right, ms | Both within .10 | All checks |
|---:|---:|---:|---:|:---:|:---:|
| **80** | **3.0500** | **3.1250** | **3.2417** | no | no |
| 40 | 9.5106 | 9.5750 | 9.5500 | yes | no |
| 43 | −3.1000 | −3.0167 | −3.0167 | yes | yes |
| 49 | 9.1916 | 9.3750 | 9.3667 | no | no |
| 87 | 5.0572 | 5.1250 | 5.1333 | yes | no |
| 103 | 3.7416 | 3.7750 | 3.8333 | yes | no |
| 118 | 4.1970 | 4.7250 | 4.1333 | no | no |
| 120 | 9.7500 | 9.6333 | 9.6333 | no | no |
| 122 | 4.2152 | 4.1333 | 4.2167 | yes | no |
| 141 | −9.4249 | −9.2833 | −9.2750 | no | no |
| 189 | −6.2787 | −6.2500 | −6.1833 | yes | yes |
| 215 | 8.8006 | 8.7500 | 8.7667 | yes | yes |
| 219 | −2.9069 | −2.9917 | −2.9333 | yes | yes |

Negative means the competing mark was earlier. **8/12** controls
passed the main rule, 9/12 the narrower search, 8/12 the wider
one and 4/12 the alternative band. Only **4/12** passed all
versions with a range ≤.10 ms. Moving the rival 15 ms farther
away left **0/13** passes under the complete rule. Seven shifted
windows had two usable channel gaps, with no passes among them.
Six lacked at least one required peak (lines 43, 122, 141, 189,
215 and 219). These are unavailable measurements. All 13
unshifted cases had both gaps. Timing at a supplied annotation
can be informative even when a repeat measurement is ambiguous.

## Do the pulses repeat?

A used stable triples on the stereo energy envelope. B searched
for consistent repeated waveforms in each channel. Both worked
on anonymous 80 ms clips, including the isolated controls. No
timings or original IPI values were supplied to the algorithms.
See [A](crossing-rms-plan.md) and [B](crossing-audio-plan.md).
The organizer had seen the table and wrote B. These are automated
measurements, with no independent human labels.

| Measurement | Close on 12 controls | Isolated on 12 controls | Both windows of line 80 |
|---|---:|---:|---:|
| A gave a period | 3 | 4 | 0 |
| A within .10 ms of table | 0 | 0 | 0 |
| B gave a period | 4 | 2 | 0 |
| B within .10 ms of table | 3 | 0 | 0 |

On the target, A found two competing periods (2.3792 and 3.1917 ms).
For the isolated mark it found four candidates spanning 3.1750 to
6.3646 ms. B's strongest lags for the close mark were 3.0083 and
6.3250 ms. On the isolated mark both favored 3.2000 ms, with
correlations below .25. Choosing just the favorable period would
override the abstention rule. Across the 26 windows the two
methods never jointly confirmed a field. B on line 87 was the
only method with estimates for both marks in one coda. The
absolute errors were .0083 and 1.6958 ms. Of the 12 controls one
isolated field matched the corresponding close gap. Line 80's
isolated field missed it by .141667 ms.

These measures have low coverage even on controls. Peaks picked
near supplied times do not establish two sources. A failed timing
check does not establish a bad annotation. There is no supported
error rate, identity or listener response. To decide between the
two explanations we need another synchronized receiver with
different interference and independently marked pulse trains.

## Post hoc · Does the shape change near the competing mark?

After seeing the peak locations we [specified a comparison](crossing-template-plan.md)
before calculating waveform correlations. For each of 13 queries,
rank its own isolated click against the 12 other isolated clicks.
Compare 1.5 ms of sound at the query mark, then at the signed delay
of its competing mark. Both channels share one alignment correction
within ±.25 ms. A higher ratio of the second to first RMS means
more relative energy near the competing mark.

On line 80 the paired isolated waveform ranked **first** at the
original mark (mean absolute correlation .9331) and **tenth**
at the later one (.2671). The second-to-first RMS ratio was 6.171
on the close window versus .160 on the isolated one. This fits an
additional sound near the later mark. The same combination of
first rank, subsequent rank loss and increased relative energy
occurred in **7 of 8 controls** with a later competing mark. On
the eighth, line 215, the mate stayed first. In all four controls
with an earlier competitor, the paired template already missed
first rank at the selected mark. Relative energy rose on all 13.

These controls also contain a nearby click by design. The shape
change is common to overlaps and does not specifically explain
why one stored IPI matched the gap. As a separate post hoc
observation, each measured separation on line 80 is within 12
frames of its stored **IPI** (about 377 frames). That compares
to a different number from the predeclared **gap** of 366.
It cannot rescue the gap test or identify the source of a peak.

Codex selected the test, implemented and ran it. A separate
calculation reproduced the signed timing counts, B decisions
and waveform comparisons. The earlier table result stands.
No claim of independent field replication.
