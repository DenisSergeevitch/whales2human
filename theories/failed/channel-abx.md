# T02 · Matching one pulse across stereo channels

**Retire the three-pulse correction.** On 453 stereo clips it fixed 20 choices
and broke 19. With the channels swapped and peaks detected again it fixed 16
and broke 21. Even windows just before the peaks could be matched well above
chance when the two channels were aligned.

[Local plan](../../experiments/channel-abx-plan.md) · [Replay](../../experiments/README.md#stereo-window-matching)
· [Shared rhythm](../current/shared-rhythm.md) · [Previously tested cross-tag spectra](sensor-shape.md)

## The two choices

We tested a possible aid to linking events before assigning sources. In each
[DSWP clip](../../SOURCES.md#s07-wham-clips), take the first five peaks with
resolved interchannel delay under [T-83](../../experiments/waveforms-report.md).
Use peaks 1–3 to estimate a channel correction. Can X on channel 2 be identified
as A or B on channel 1, using only the shape of its spectrum? A and B are
peaks 4 and 5. Query each once without seeing the other query. Time and
interchannel delay locate the windows and define the reference answers.
Neither is a feature in the distance calculation.

The [plan](../../experiments/channel-abx-plan.md) was saved at local revision
`5424e6db` and the scorer at `07e8397e` before scoring. The archive had already
been studied in T-83. The design borrows from [speech comparisons](../../SOURCES.md#sabx-speech-comparisons).
Here an answer refers to simultaneous audio windows. A detected peak can be
noise, a reflection or a mixture. No caller or recipient is identified.

Of 1,501 files, drop 472 other views in the T-83 exact-overlap graph and the
representative of the 1301 group. Of the 1,028 left, 269 were mono, four had
identical channels and 302 lacked five qualifying peaks (307 when reversed).
This left 453 clips in the first direction and 448 in the second. A swapped
view reuses the same recording. No training across clips was needed.

## How much did correction help?

The raw feature is the mean-centered log power over twelve bands at 2–8 kHz in
a 4 ms Hann window. Add the average interchannel difference in this feature
from peaks 1–3 to X. Choose the smaller squared distance. The difference may
change with position, propagation or source. High-band (9–17 kHz) delay checks
select the windows. The bands draw on common samples and do not guarantee
independent measurements.

| Rate | Original raw → corrected | Swapped raw → corrected |
| --- | ---: | ---: |
| 44.1 kHz | 8 → 11 of 12 | 8 → 8 of 12 |
| 48 kHz | 476 → 472 of 536 | 465 → 460 of 526 |
| 96 kHz | 62 → 62 of 62 | 62 → 62 of 62 |
| 120 kHz | 292 → 294 of 296 | 291 → 291 of 296 |
| Total | **838 → 839 of 906** | **826 → 821 of 896** |

The target was a gain of at least five percentage points in each direction.
We saw +0.11 and −0.56. In the first direction the gains ranged from −0.22 to
+1.35 points after dropping each sampling rate and from −0.13 to +0.49
after dropping each successive 100-ID block. Neither the files nor queries can
stand in for independent encounters. Dates are absent and edited copies may
survive. These are finite-archive sensitivities.

- Both methods got 819 queries right and 48 wrong. Correction fixed the
  second query in 363.wav and broke the first in 1455.wav. Both missed
  both queries in 1477.wav. Run with `--details` for every peak frame and miss.
- Corrected level alone got 810/906. Using the next eligible clip's offset
  within the same rate gave 826/906. Redetecting in reverse gave 794/896 and
  815/896 respectively.
- Allowing both queries together and requiring one of each answer gave
  882/906, or 441/453 pairs. Swapping channels gave 860/896. A common shift of
  both X vectors cancels in the difference of the two squared assignment costs.
  This easier task cannot test the correction.

## What was audible outside the target?

The planned earlier-window control gave 653/906. We then fixed a
[diagnostic](../../experiments/channel-abx-plan.md#timing-diagnostic-after-the-primary-score)
at local revision `9fbc77b7`. All windows, including calibration, moved.

| Time before channel 1 / channel 2 peak | Original | Redetected in reverse |
| --- | ---: | ---: |
| 10 / 10 ms | 653/906 | 671/896 |
| 30 / 30 ms | 645/906 | 665/896 |
| 10 / 30 ms | 441/906 | 449/896 |
| 30 / 10 ms | 461/906 | 443/896 |

Moving one channel relative to the other brought performance close to chance.
Synchronous detail outside target peaks supports matching. The 96 kHz clips
alone gave 62/62 at both synchronous offsets. These windows may contain other
clicks, shared electronics, echoes or common background. The comparison does
not isolate any one explanation.

A second implementation read the original samples at all reported frames,
computed a direct Fourier transform and compared dot products. It agreed on
every score in both directions and all offsets. This checks arithmetic
conditional on the T-83 detector and grouping. It cannot validate those
assignments or replicate a biological result. Next use separately clocked,
independently localized hydrophones, with synchronized non-target windows
and encounter-level splits. No discovery or progress check changed.
