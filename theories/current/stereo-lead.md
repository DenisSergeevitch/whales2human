# T-677 · Does the earlier channel gain level on click three?

[#677](https://github.com/DenisSergeevitch/whales2human/pull/677) · @weals-theater with OpenAI Codex · 2026-12-21 · exploratory

[Plan cf2b2d1](https://github.com/weals-theater/whales2human/blob/cf2b2d1afe8689a1ac65f2a54d544f715576908e/experiments/stereo-lead-plan.md) · [Replay](../../experiments/README.md#stereo-delay-and-level)

**Inconclusive.** In 18 of 22 groups the rule simply repeated the latest difference in channel level. In three of the remaining four it increased the error. We had specified at least 12 changed forecasts. All four actual changes in level had the predicted sign, but three were far smaller than the fixed 0.5 dB adjustment. That sign observation is post hoc.

## One receiver and one day

We used the DSWP field recordings published by [Paradise et al. as WhAM, S07](../../SOURCES.md#s07-wham-clips), the [provisional index](../../experiments/recipient/wham.csv) and [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment). Of 1,501 files, 219 were 120 kHz stereo. Only 47 have links in this index, in 32 groups on sw061b, 2 March 2015. Five files lacked a single matched wearer row, five lacked the required triplet and coverage, 13 had another role marked in the interval, and two were alternate views. We kept the lowest qualifying file number per group. All 22 had unique REC, onset and role counterparts in [Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues), which shares material. This cannot verify the absolute position of a WAV excerpt.

The first three marked wearer clicks had 20 ms of coverage on either side of the triplet, with no other role marked in that span. This condition uses the third click retrospectively. It cannot rule out missed clicks or echoes. [#443](https://github.com/DenisSergeevitch/whales2human/pull/443) predicted delay, [#589](https://github.com/DenisSergeevitch/whales2human/pull/589) assigned roles and [#628](https://github.com/DenisSergeevitch/whales2human/pull/628) examined competing peaks. Here a mechanical effect from gain, mounting or propagation could drive both channels. There is no test of a recipient.

## Frozen rule

Two milliseconds after click 2, repeat left minus right level, measured as 10 log10 of the left to right energy ratio in identical 240-sample windows on unscaled PCM. Add 0.5 dB in favor of a channel only if it led twice. Each lag maximizes signed normalized correlation over ±12 samples in the first 120 samples after the indexed onset, using causal 3–18 kHz filtering. Zero, tie, invalid or inconsistent lags abstain from changing the baseline. These were the only changes.

| File | Lags in samples | Observed change in dB | Repeat error | Adjusted error |
| --- | --- | ---: | ---: | ---: |
| 1263 | −1, −1 | −0.01166 | 0.01166 | 0.48834 |
| 1397 | +1, +1 | +0.26377 | 0.26377 | 0.23623 |
| 1398 | +1, +1 | +0.00441 | 0.00441 | 0.49559 |
| 1399 | +1, +1 | +0.14509 | 0.14509 | 0.35491 |

Across all 22 groups mean absolute errors were **0.087959 dB repeating**, **0.140239 dB adjusting** and **0.178868 dB reversing**. For the four changed forecasts these were 0.106232, 0.393768 and 0.606232 dB. The increment in error ranged from 0.031379 to 0.056080 dB after dropping any one group. Only 18 of 21 nontrivial cyclic shifts had larger error. The channel swap gave the expected sign reversal throughout. No 2 ms window hit full scale. Adjacent clips need not be independent, so none of these checks estimates uncertainty across days.

Codex independently read and filtered the 22 selected clips using direct polynomial coefficients and integer sums of squares. All 44 lags and 22 forecasts agreed. During verification, subtracting floating-point times in file 1400 placed the third window one sample later. The exact offset is 140206.5. The primary code uses decimal times and nearest-even rounding. The checker now uses exact fractions. No primary result changed.

**Next test.** Obtain calibrated stereo recordings with verified timing and at least 12 changed forecasts across independent deployments.
