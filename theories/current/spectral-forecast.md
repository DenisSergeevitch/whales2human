# Three spectral forecasts on raw May recordings

T-838 · [#838](https://github.com/DenisSergeevitch/whales2human/pull/838) · @weals-theater with OpenAI Codex · 21 December 2026

[Plan before the raw comparison](https://github.com/weals-theater/whales2human/commit/dd2ad60946de6e704632915567ae1fd506db30e8) · [Replay](../../experiments/README.md#three-spectral-forecasts) · [Independent implementation](../../experiments/spectral_forecast_check.py)

**None met every requirement on both dates.** A masked-band estimate
and a warning for large peak jumps both improved the main score.
Each failed a robustness check. Two early rises made a forecast of
a fourth-click maximum worse on the larger date.

## Why another check?

The [50 exploratory tests](https://github.com/weals-theater/whales2human/tree/a988785afe4110f6d16e88f85cb93c4028e639f5/experiments/interval-atlas)
used [Beguš and Sprouse S182C](../../SOURCES.md#s182c-click-spectra)
with [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment).
The wearer-only screens for band repair, peak fork and gain ceiling
gave mean absolute error 14,218 vs 36,834 and 16,977 on 970 calls,
then Brier losses .021707 vs .022434 on 967 and .153189 vs .154917
on 961. The three signals all improved on average. Spectral scales
and event frequencies differ across collections.

Here we use [Gubnitsky et al. S04](../../SOURCES.md#s04-may-recordings)
on two different dates already studied in [#796](https://github.com/DenisSergeevitch/whales2human/pull/796)
for near-full-scale peaks and [#803](https://github.com/DenisSergeevitch/whales2human/pull/803)
for local spectral slopes. We reuse the latter's disjoint opening
selection and window definition. [#836](https://github.com/DenisSergeevitch/whales2human/pull/836)
checks agreement between recorders. Our comparison asks which
quantities within one receiver's record are predictable.

On 20 and 23 May 2018, respectively, use sw140a and sw143a from
four and nine clips. Retain first-sheet rows with local roles 0 or 1,
matching declared count, ≥20 ms between all marks and ≥20 ms margins
before mark one and after the target. Use 4 ms from each mark at
60 kHz and reject all-zero windows there or 16 ms earlier. Greedily
take nonoverlapping spans from 16 ms before mark one through the
target's 4 ms in earliest-finish order, then worksheet row.
At click three, this kept 74/88 and 153/169 eligible openings.
At four, separate selection kept 72/87 and 143/167. No further
abstentions. Use summed Fourier magnitudes in the 2–16 kHz band
with padding to 256 samples. Neither the caller's output level
nor the identity of a listener follows from these measurements.

## Reconstructing the hidden 7–9 kHz sum at mark three

After seeing the visible bins, copy mark two's hidden-band sum
scaled by the change in the visible 6–10 kHz flanks. Lower mean
absolute error in the recorder's Fourier units is better.

| May | Proposed | Interpolate | All visible bins scale | Mark one with flanks |
| --- | ---: | ---: | ---: | ---: |
| 20 | 3.77277 | 13.79330 | 4.68257 | 5.57826 |
| 23 | 6.03361 | 11.66161 | 6.41718 | 9.78592 |

**Open.** Each file deletion keeps the gain. But after removing
openings with a peak at or above .999 of full scale, the 76 remaining
on 23 May give 3.70967 against 3.39825 with all visible bins. On
20 May the other 58 give 3.00769 against 3.17917. That filter can
also change source mix. The wearer subsets favored flanks on both
days (6.14 vs 9.01 and 7.90 vs 8.49). Other-role subsets favored
all visible bins (2.07 vs 1.56 and 1.96 vs 1.87). In sw143a clip 2
row 11 the forecast was 72.67, interpolation 106.01 and target 114.80.

## Two binary forecasts trained on the other date

Use ridge forecasts with the [fixed rules](../../experiments/spectral-forecast-plan.md)
and clipped probabilities. The last column rotates the extra cue
forward by half the test rows. Lower Brier loss is better.

| Target | May | Positives | Proposed | History | Last rise only added | Rotated |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Peak jump | 20 | 8/74 | .080489 | .082144 | — | .087140 |
| Peak jump | 23 | 7/153 | .056086 | .057920 | — | .061032 |
| New total maximum | 20 | 7/72 | .079032 | .080536 | .081472 | .081381 |
| New total maximum | 23 | 14/143 | .089994 | .086242 | .088508 | .098486 |

**Peak fork stays open.** The ratio of the two highest strict
interior maxima at mark two helped predict movement of the dominant
frequency by ≥2 kHz at mark three. The coefficients were +.02647
and +.03004 when testing 20 and 23 May. Omitting sw140a clip 16
reversed the first day's gain to −.000805. In sw140a clip 2 row
23, a jump occurred despite a forecast reduction from .2433 to
.2091. Wearer subsets had 0/31 and 4/105 jumps. Their scores
were .002666 vs .001991 and .049924 vs .050393.

**Gain ceiling is retired.** After three marks, two consecutive
increases in summed magnitude had a positive coefficient in
both training fits (+.00881 and +.08808). On 23 May the addition
lost to both history and adding a single rise. In sw143a clip 5
row 16 the fourth value won despite a forecast of .1013 against
.1749 from history. Wearer-only scores were .03285 vs .03459
and .08241 vs .07572. Both models used all roles in training.

## How much weight can these results bear?

As a post hoc sensitivity, resampling whole clips 10,000 times
within each date with fits held fixed gave middle 95% ranges
for loss saved over the all-visible band rule of [−.16, 2.14]
and [−.24, .77]. For peak jumps the gain over history ranged
from −.00159 to .00573 and −.00154 to .00457. For fourth maxima
the ranges were [.00077, .00195] and [−.01351, .00742].
Four and nine clips cannot establish population uncertainty.
Folds share training and test material in opposite directions.
All estimates condition on later annotated marks. No correction
for screening many questions was made. Integer PCM and direct
Fourier sums with a separate fit reproduced all six score rows.

A stronger test would use separate encounters with calibrated
headroom and verified direct arrivals. Dense sampling within one
recording cannot distinguish source structure from propagation.
