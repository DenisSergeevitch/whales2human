# T02 · An intervening train did not justify adding 10% to the next gap

**The longer forecast lost on all five later dates with a score.** Two
recurring pulse shapes often interleave. The receiver has no independent
second view to tell whether two whales produced them.

[T02](../current/array-pace.md) · [Plan and decisions](../../experiments/taiwan-pulses-plan.md)
· [Replay](../../experiments/README.md#taiwan-pulses) · [ASACTER credits](../../SOURCES.md#s468t-taiwan-audio)

## What is actually in the recordings?

The [ASACTER team](../../SOURCES.md#s468t-taiwan-audio) supplies a separate
Pacific collection for a rule that lost on [paired cuts](https://github.com/DenisSergeevitch/whales2human/pull/459)
and in the [Marianas](https://github.com/DenisSergeevitch/whales2human/pull/462).
These are selected excerpts. The recordings do not identify recipients.

Across 114 WAVs on 12 filename dates, five are mono (88 s) and 107
contain two identical channels (1,523 s, all 292,416,000 frames).
In the other two, 35037622 and 35084257, the second channel matches
the first times 19.44779 within 234 integer units out of 2³¹ except
at overload. All 166 and 2,592 overloads, respectively, map to the
most negative code, including positive peaks. Measuring a direction
from those differences would mistake distortion for another view.

- 30325948 and 30326683 have identical hashes. Keep only the former.
  Fingerprinting exact quarter seconds about high peaks found 39
  matches between them. No exact match across days.
- Searching correlations of millisecond envelopes over overlaps of
  ≥2 s found more. Compare 24153738 to the start of 24053388, then
  24153744 to the same file at 15 s. Raw correlations .974 and .973
  over 5 and 11 s. All three are in the excluded coda subset.
  Two further envelope flags on 27 July against 30335629 have raw
  correlations below .02 in magnitude at those offsets. Only one of
  the three qualifies. These screens can miss other edits.
- Exclude six date conflicts or blanks and 43 remaining files with
  other or missing sound labels. Use 10 early and 54 later clips
  after deduplication. Never join discontinuous cuts. Shared filename
  dates stay together. The number of independent animals is unknown.

## What we predicted

Use only the first channel. After causal bandpass filtering and taking
every fourth sample, find isolated energy peaks over eight times the
previous half-second block's median. Keep an internal waveform delay
if the strongest absolute autocorrelation in 2–9 ms is ≥.20, away
from the search edges and within five 48 kHz samples of the envelope
estimate. No coda or body-size inference. Two different delays can be
different reflections of one source. See [the voice-marker test](../current/voice-marker.md).

At 40 ms after B2, repeat B's latest gap L. Extend to 1.1 L only if
the previous retained peak belongs to a second recurrent delay A,
inside that gap. Within each pair require lags within six samples,
between pairs ≥18 samples and ≥40 ms between marks. Both gaps must
be 250–1,200 ms. The detector uses <21 ms of lookahead. Target the
first B2-like peak after issue through B2 +1.5 s, with a further
40 ms of clip coverage. A missed pulse can make the extension look
good. Lack of a match is unknown. A heard at the receiver could
reach B much later or never. We compare timing at one recorder.

## How it failed

Use mean absolute error in ms, averaging first within each date.
Early development included looking at the marks. From 2,381 peaks,
836 passed the shape test. 404 had usable histories. 139 cues gave
116 scores, 113 from 26 May 2024. Only 15 improved. Error on three
dates rose from 114.212 to 139.115. The planned transfer used the
same rule without fitting.

Later, 5,875 peaks gave 2,484 marks. Exclude 344 near the end, 850
without a recent match, 258 with too short a gap and 115 ambiguous.
Of 917 decisions, 631 lacked the cue. On 439 of these with targets,
applying the extension anyway cost 32.761 ms across six dates.

| Later date | Cues | Scored | Improved | Repeat | Extend |
| --- | ---: | ---: | ---: | ---: | ---: |
| 8 Jun 2025 | 91 | 54 | 18 | 279.06 | 299.82 |
| 12 Jul | 109 | 93 | 24 | 185.50 | 212.94 |
| 27 Jul | 59 | 53 | 12 | 147.00 | 166.71 |
| 29 Jul | 23 | 12 | 3 | 146.38 | 157.57 |
| 27 Jun 2026 | 4 | 1 | 0 | 4.90 | 78.44 |
| 4 Jul | 0 | 0 | 0 | — | — |
| Equal dates with scores | 286 | 213 | 57 | 152.57 | 183.10 |

36 later clips contributed scores. The extension cost 30.532 ms,
19.778–35.366 omitting a date. All 32 sign flips were at least as
favorable to extension. Even on the four dates with ≥10 scores each,
every date lost. Giving each of the 73 unknowns its best saving of
0.1 L allows +3.106 ms across the five dates, short of the planned
+5 ms. Missingness could still change the sign.

At B2 sample 113076 in [30327304](../../SOURCES.md#s468t-taiwan-audio)
on the 48 kHz clock, B repeated 15,947 ticks with 15,949. The error
rose from .042 to 33.181 ms. Earlier in that very clip at 93449
a jump from 52,264 to 69,278 ticks favored extension, 354.458 to
245.575 ms. Neither sequence identifies a listener.

- Keeping disjoint histories through the horizon cost 18.296 ms on
  66 scores. Excluding nearly fixed cross-delays cost 30.292 on 203.
  Requiring A's gap within 20% of B's cost 15.068 on 112. One cue
  already had a B-like mark in the 40 ms wait. Removing it still
  cost 30.581. Even choosing the best extension from 0 to 10% for
  each individual day in hindsight saved under 5 ms on every day.
- Shuffling the internal lags within each later file 999 times gave
  median 79 scored cues and 95th percentile 95 against 213. Rotating
  them intact after seeing that result gave 168 and 186. None reached
  213. Early counts were 116 against medians 32 and 98. Timing and
  shape cluster together. The count includes finding a target. It
  does not measure a successful forecast or establish two animals.

A [second implementation](../../experiments/taiwan_check.py) read the
WAVs independently, recomputed all 3,320 selected marks by direct
correlation and matched all 1,321 decisions including unknown targets.
The next test needs genuinely independent channels or two synchronized
tags to distinguish a second source from changing echoes and losses of
detection. Retire this extension on these tracks.
