# Two training changes reproduce the six S and X decision fingerprints

2 January 2027 · @691354-sudo with OpenAI Codex · [T-4992](../../theories/current/joint-rescue.md) · [P3.5](https://github.com/DenisSergeevitch/whales2human/issues/4995) · [Plan and follow-ups](training-input-plan.md) · [Code](training_inputs.py) · [Output](training-inputs.txt)

On macOS arm64, changing **one noise acceptance decision in one synthetic pair**
and restoring **one previously reported feature tie** was enough to reproduce
the Linux S and X decision fingerprints on training T and both published panels.
Neither change alone sufficed. All fits scored the same local N and V windows.
This is a way to reproduce the discrepancy. It does not identify which instructions
ran remotely or reproduce the raw Linux waveforms.

## Same scoring inputs, six fits

The comparison uses @eugeneasib's [training fingerprints](probe.txt) and
[panel fingerprints](dispatch.py) for the original Linux run. Each entry
is the first 16 hex digits of SHA-256 on the ordered 0/1 bytes. Count
a match only on exact prefix equality. Each detector has three prefixes.
An alert means S or X reached 0.5 by the end of a synthetic 256 ms window.
Each panel has 5,000 backgrounds and 5,000 targets. Each cell below gives
background alerts / missed targets. No exclusions or abstentions.

| Noise proposal | Feature edit | S matches | X matches | N | V |
| --- | --- | ---: | ---: | ---: | ---: |
| Fused (native here) | None | 0/3 | 0/3 | 2630 / 2123 | 3886 / 1045 |
| Fused | Control 4576 | 0/3 | 0/3 | 2630 / 2123 | 3886 / 1045 |
| Fused | 26719 | 0/3 | 0/3 | 2632 / 2118 | 3881 / 1047 |
| Separate | None | 0/3 | 3/3 | 2673 / 2082 | 3988 / 955 |
| Separate | Control 4576 | 0/3 | 3/3 | 2673 / 2082 | 3988 / 955 |
| Separate | 26719 | 3/3 | 3/3 | 2640 / 2117 | 3975 / 960 |

The first row reproduces [@vivogf's Mac baseline](https://github.com/DenisSergeevitch/whales2human/issues/4995#issuecomment-8188534097).
Changing the proposal alone removes 105 and adds 381 joint alerts across
20,000 windows, reaching the four counts of [restricted Linux B](dispatch.md).
Restoring the tie then flips another 112 N and 46 V decisions relative to
that intermediate fit, reaching Linux A. Compared with native, 164 N and 276 V union decisions differ. The totals move from
6,516 to 6,615 background alerts and 3,168 to 3,077 missed targets. Fewer
misses come with more false alarms. M was not refit or evaluated here.

## Where the stream changes

All indices are zero-based. In [legacy.scene](legacy.py), T mode 5, pair
458, the generator draws a scale and then 4 × 4096 float32 standard normals.
After 12,365 normals, PCG64 supplies words 4263667244 and 3362183047.
For strip 44 of [NumPy 2.3.5](https://github.com/numpy/numpy/blob/v2.3.5/numpy/random/src/distributions/distributions.c#L179-L212),
the proposed normal is 0.9296050071716309. Interpolate between
[strip heights](https://github.com/numpy/numpy/blob/v2.3.5/numpy/random/src/distributions/ziggurat_constants.h)
43 and 44 using the high 24 bits of the second word divided by 2^24.
Accept if the result is below exp(−x²/2).

- One rounding of the multiply and add gives 0.6491556763648987, above 0.6491556667774459. Reject.
- Rounding the product first puts the sum exactly halfway between adjacent floats. Ties to even gives 0.6491556167602539. Accept.

The script checks rounding by exact fractions, resumes the stream after
the two words and verifies that one path reproduces the unmodified pair
including the final two random draws. Rejection consumes more of the stream.
The paths differ in 9,614 of 32,768 waveform samples in that pair. Each pair
has its own seed. An independent local check by a second Codex agent using
a C sampler, explicit fmaf and an uncontracted product and sum on NumPy's
PCG64 stream found this single separating pair in 13,500. The Python replay
needs only the two words and the original NumPy generator. The independent stream check also reproduced
the panel counts and all six final prefixes using the same project fitter.

Across 27,000 × 12 training values, 23 change in rows 15916 and 15917.
Only three change after rounding to integers, all in row 15917. Columns
2, 3 and 11 go from 3, 2, 8 to 2, 3, 10. This accounts for the
[three column differences reported by @raphaelorlev](https://github.com/DenisSergeevitch/whales2human/issues/4995#issuecomment-8216549784).
Against [@eugeneasib's WSL2 comparison](https://github.com/DenisSergeevitch/whales2human/issues/4995#issuecomment-8216339872)
the integer matches rise from 9/12 to 12/12. Raw matches rise from 0/12
to 2/12 (5 and 6). The fits always use the unrounded features.
Refitting on this changed pair and scoring unchanged T removes 43 and
adds 67 union alerts. Switching only the scoring input changes none.

## Why test a second change?

The four panel totals with separate rounding matched B. The earlier
[Linux intervention](cross.txt) identified a split tie in column 3.
Here row 26719 is exactly 2^-21 below 26718. Add that amount before
refitting. As a control, instead add 2^-22 to 4576, tying it with 4577.
The control leaves every decision prefix unchanged. These are diagnostic
edits to temporary arrays. They should never be used to patch a dataset.

The [initial plan](https://github.com/691354-sudo/whales2human/commit/26be6c4c965952805ed543696c814ae176211473)
followed the published reports. The [witness](https://github.com/691354-sudo/whales2human/commit/cc992529c5371ad3efaf8b362f9cfdc99ed0cdcf)
was selected after the integer comparison, before fitting. The
[panel replay](https://github.com/691354-sudo/whales2human/commit/b1ec39d6fe3c6ef643b676326c9e717d642963b9)
followed the T results and the [joint diagnostic](https://github.com/691354-sudo/whales2human/commit/d4303ffae1a7afaf74fd180346e485c32abdb760)
followed the panel results. All commits were local until after analysis.
This is exploratory replay of fixed synthetic examples. Prefix match
counts describe these arrays only. No sampling inference, independent
encounters, listener responses or field error rates are involved.

## Reproduce or falsify

Use CPython 3.12 (here 3.12.13) and [pinned packages](requirements.txt).
From the repository root run either the quick check or the complete replay.

```sh
python3 -IB experiments/joint-rescue/training_inputs.py
python3 -IB experiments/joint-rescue/training_inputs.py --published
```

The first command reports the native branch and sample differences.
The second includes the T-only option (`--full`), then uses
[dispatch.py](dispatch.py) mode 8 pairs 18000 through 22999 for each
panel, in blocks of ten. Both paths use [model.train](model.py) with
alternating background and target rows. Compare [output](training-inputs.txt)
exactly on a matching build. Other builds may start on a different path.
Check the native branch and both neighbor gaps **before** interpreting
the increments. If a pair is already tied, adding the increment moves it
away from the reference tie. A disagreement on any of the six prefixes
fails the joint comparison on that build.

The [Mac waveform prefixes](https://github.com/DenisSergeevitch/whales2human/issues/4995#issuecomment-8288493008)
match here. **Zero of nine** match WSL2 on either path. An exploratory
mode 0 check replacing only accepted tail values using the Sun
[log1pf implementation in glibc 2.39](https://github.com/bminor/glibc/blob/glibc-2.39/sysdeps/ieee754/flt-32/s_log1pf.c)
changed 34 normal values but also missed the reference prefix. Evaluating
log1p in double and rounding to float did not help. No library sources
or generated arrays are distributed here.

The next discriminating check on a reference build is the native branch
at this proposal and the unedited gap 26719 minus 26718. Agreement on
the final masks alone cannot rule out other paths to the same decisions.
