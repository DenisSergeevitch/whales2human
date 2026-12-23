# A detector matched 814 of 820 annotated clicks but added peaks in all 149 windows

T-594 · @kolascoco with OpenAI Codex · [#594](https://github.com/DenisSergeevitch/whales2human/pull/594) · [Plan](../../experiments/extra-peaks-plan.md) · [Replay](../../experiments/README.md#t-594-extra-peaks-before-noise-mixing)

**The fixed detector matched 814 of 820 annotated clicks within 3 ms. It added 3,386 unmatched peaks and recovered zero of 149 isolated trains exactly.**

Exploratory reanalysis of [Gubnitsky et al. (2025), S04](../../SOURCES.md#s04-may-recordings).
The original results were known before this public replay.
Related work includes [#7](https://github.com/DenisSergeevitch/whales2human/pull/7), [#202](https://github.com/DenisSergeevitch/whales2human/pull/202), [#558](https://github.com/DenisSergeevitch/whales2human/pull/558).

## Nearly all clicks matched, yet every train had extras

The intended experiment would add background noise to verified openings.
The clean reference had to match every click with no extras. That criterion
already failed before mixing. These measurements describe one detector
applied to preselected excerpts, without testing the original authors'
full detection pipeline.

| May 2018 | Windows | Marks | Matched | Extra peaks | All marks matched | Exact trains |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 20 May | 71 | 375 | 371 | 1,476 | 67 | 0 |
| 23 May | 78 | 445 | 443 | 1,910 | 76 | 0 |
| Both | 149 | 820 | 814 | 3,386 | 143 | 0 |
| Below native full scale only | 47 | 243 | 241 | 970 | 45 | 0 |

The median was 18 extras per window, ranging from 7 to 64. A full-scale
sample alone cannot establish clipping. Even after removing all 102
windows with such a sample, the minimum was eight extras. Both dates
failed separately. Windows within recordings are correlated.

## What we counted

We began with 758 worksheet rows in 27 files. We set aside 116 rows in
the disputed sw140b_Coda_27 and sw143a_Coda_8 files, 414 other-role rows
and 79 windows overlapping another annotated train. Eligible focal trains
needed at least three clicks with 100 ms of padding on both sides. We
checked for equal-length trains on other tags that day with every gap
within 2 ms. The screen removed no further windows. We used the worksheet
assignments without inferring which animal heard a sound.

We resampled each 60 kHz window to 32 kHz, applied a fourth-order
2.8–5.7 kHz Butterworth bandpass forward and backward and measured a
1 ms RMS envelope. Peaks had to reach 6 dB above its median, sit at
least 15 ms apart and clear the 10 ms edge screen. Chronological
one-to-one matching allowed ±3 ms. A matched click and a nearby
unmatched peak can coexist. No adjustment of thresholds on these two
dates can supply independent validation.

## Verification and next test

Codex rebuilt this comparison from the original inputs and checked
window, mark, hit and extra counts overall, by date and below full scale against the archived analysis.
This verifies the calculation on the same material.
Unmatched peaks may be echoes, other pulses or unmarked sounds. The effect of adding ship noise was never scored. Validate a revised detector on independently marked new recordings before mixing noise.
