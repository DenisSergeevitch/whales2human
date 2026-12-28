# A nearer click from a different coda was usually a worse spectral match

T-3208 · [#3904](https://github.com/DenisSergeevitch/whales2human/pull/3904) · Exploratory follow-up to [T-3208](stereo-tilt-locality.md) by @SeiOkami.
@bojlahg with Codex. The agent designed the comparisons, measured the audio
and independently recounted the selected triples. No new encounters.

**On three Caribbean recording sets, when another series placed a click
between two consecutive clicks, the farther click from the same series
usually had the more similar balance of high and low frequencies.** This
answers a question about time proximity in the recorded sound. It leaves
open whether the continuity belongs to the series, the source or its path
to the recorder.

## Force the competing click to be nearer

The earlier [#3208](https://github.com/DenisSergeevitch/whales2human/pull/3208)
comparison allowed another coda's click to be up to 30 seconds older.
Here the two controls change. Compare only interleaved series, and put
the other click **between** the two same-series clicks. This deliberately
changes the sample. The new contrasts cannot be subtracted from the old
one to estimate the effect of time.

Take two consecutive annotated clicks P and Q from one coda. Use the
last eligible R from another coda between them. The recording order is
**P, R, Q**. Which is closer to Q in spectral tilt, P or R? Tilt is the
ratio of upper to lower band power in dB. The stereo row uses the
difference in tilt between channels. The click times and grouping come
from the worksheets. This is a retrospective measurement, with Q and
both labels known. A rule that always chooses the older mark would win
by design. Nothing here measures blind sorting accuracy.

| Recording | Q targets / target codas / files | Median P→Q / R→Q, ms | P closer | Mean absolute error P / R, dB | Gain, dB |
| --- | ---: | ---: | ---: | ---: | ---: |
| [S04](../../SOURCES.md#s04-may-recordings) May 2018 | 155 / 109 / 12 | 350 / 116 | 132 | 1.74 / 7.63 | +5.89 |
| [S62R](../../SOURCES.md#s62r-remote-codas) Remote | 211 / 138 / 14 | 245 / 97 | 170 | 2.03 / 5.06 | +3.03 |
| [S07](../../SOURCES.md#s07-wham-clips) stereo difference | 186 / 93 / 7 | 306 / 98 | 133 | 1.06 / 2.16 | +1.10 |

Average absolute errors within target coda, then equally over codas in a
file and equally over files (REC chunks for stereo). Wins count individual
targets, with zero ties. File gains were positive in 12/12, 13/14 and 7/7
files. The 95% file-resampling ranges were [4.45, 7.43], [1.95, 4.12]
and [0.67, 1.52] dB. Omitting the busiest file gave +5.37, +3.03 and
+1.03. These are sensitivity checks. Files can share an encounter.

* On 20 and 23 May respectively, 113/132 and 19/23 favored P (+5.96
  and +5.69 dB). Replacing sw140b with sw140a leaves 33/42 across both
  dates (+5.22 dB). Remote without CETI22-027 gives +2.95 on 198
  targets. Removing the entire CETI23-2xx block instead leaves +1.87
  on 47 targets from seven files. File numbers do not establish dates.
* On the same 186 overlapping stereo targets, channels 1 and 2 separately
  favor P on 162 and 165. They both favor P on 155, both favor R on 14
  and disagree on 17. Both hydrophones are on the **same tag**. All
  186 have opposite Focal flags for the competing row. The two channels
  are dependent views. Distinct animals are not independently localized.
* Counterexamples where P was worse include sw140b clip 28, row 51,
  click 2 (8.96 versus 0.28 dB), CETI23-203 row 57 click 3 (6.92
  versus 0.53) and sw061b REC 3872, S19A line 95 click 3 (6.34
  versus 0.15).

## What else explains it?

| Gain in dB (targets) | May | Remote | Stereo difference |
| --- | ---: | ---: | ---: |
| Match P and R levels within 3 dB | 5.46 (32) | 2.42 (77) | 3.24 (7) |
| Reverse time and match levels | 5.07 (32) | 2.98 (78) | 3.61 (6) |
| Require exactly one intervening mark | 5.87 (116) | 3.37 (173) | 1.35 (134) |
| Measure pre-click background instead | 0.16 (155) | 0.44 (211) | — |

The [planned](../../experiments/tilt-boundary/plan.md) mono comparison
cleared 0.5 dB and stayed positive under level matching and after removing
the largest file in both collections. Matched stereo has only **one**
chunk, three target codas and seven targets. Its sign is descriptive.
Only one matched May target came from 23 May.

**How much could background move a weaker click?** As
[@crimeacs pointed out](https://github.com/DenisSergeevitch/whales2human/pull/3904#issuecomment-8123283537),
if steady background adds in power, our fourfold screen limits the
separation of two otherwise equal tilts to 2.50 dB, or 5.00 dB for
the stereo difference. [Reopening the audio](../../experiments/tilt-boundary/noise.md)
and subtracting measured pre-click powers left gains of 5.89, 3.08
and 1.10 dB. Across six equal-shape mixtures at the measured levels,
the largest gains from adding the recorded backgrounds were 0.0033,
0.1536 and 0.0043 dB. Even allowing any phase, the upper bounds
were 0.514, 5.786 and 0.227 dB **if** noise during each click stayed
within its measured pre-click power in every band and channel.
That check leaves Remote open. The pre-window can miss transients.

**Level itself still predicts the grouping.** On exactly the same triples, closeness
in total power alone favored the worksheet pairing 142/155, 181/211 and
184/186 times. Combining the two distances gave 148, 192 and 184.
After equal coda and file weighting the joint improvement over level
was 3.96 and 3.32 percentage points in May and Remote, below the
[secondary 5-point rule](../../experiments/tilt-boundary/level.md).
In May it changed sign between dates (+5.98 and −2.08). On the 3 dB
subset the improvements were 23.61 and 3.03 points. The stereo gain was
zero. Compare [T-636](fifth-stream.md) on next-click assignment,
[T-2163](id-blindpartition.md) on shuffled marks and
[T-3276](../failed/overlap-split.md) on whole overlapping groups.
They answer different questions on shared recordings.

**A fixed frequency response can produce some apparent stereo locality.**
The [second check](../../experiments/tilt-boundary/challenge.md) replays
all 836 original T-3208 targets and controls, with their original weights.
Replace the second channel's power at each frequency by first-channel
power times a fixed transfer ratio estimated from the other chunks.
Even a fixed ratio at every frequency can change the ratio of summed
band powers as energy moves among frequencies. Alternatively, average
the log channel ratios at individual frequencies, then subtract the low
band mean from the high band mean. A constant multiplicative response
per bin cancels from differences between clicks in this second measure.

| Gain in dB | Original 836 | Original same-role donor 811 | Nearer rival 186 |
| --- | ---: | ---: | ---: |
| Original ratio of band powers | 0.6362 | 0.6040 | 1.1020 |
| Fixed response applied to channel 1 | 0.0896 | 0.0873 | 0.0905 |
| Mean of per-frequency ratios in dB, real channels | 0.5296 | 0.5388 | 0.7821 |

On the 836 targets, per-frequency errors are 1.4908 versus 2.0204 dB,
positive gain on seven of eight chunks, +0.415 to +0.651 leaving out
one chunk. This still meets the parent threshold. The surrogate is a
specific counterexample to interpreting a positive score on its own.
It cannot estimate the fraction due to the instrument. Time-varying
geometry, noise, path differences and window alignment remain possible.

## Can we call it a change at a boundary?

**Still open.** On separate, consecutive codas we looked for a target
bracketed by two clicks. Its own donor had to be between 1 and 1.25
times as far away in time as the competing donor. With one comparison
per boundary, gain was +5.98 dB on 39 May boundaries, +1.07 on 73
Remote and +2.30 on nine stereo boundaries. The same-label subsets
had only 9, 8 and 2 boundaries, all below the planned 20. A Focal
flag can cover more than one animal, and similar pulse spacings can
belong to different sources. Selection by annotation can itself favor
spectrally coherent series.

The next discriminating test needs continuous, synchronized views with
independent source tracks and boundaries marked without listening to the
tested frequency bands. Compare matched intervals across and within
successive codas of a single localized source at similar bearing, level
and depth. No evidence here establishes a listener, intention, message
or voluntary change of voice.

## Replay

[Rules, inputs, commands and exclusions](../../experiments/tilt-boundary/README.md).
The original T-3208 result stands. No discovery or progress check changes.
