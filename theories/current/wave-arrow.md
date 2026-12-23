# Can the first four waveforms orient the fifth?

**On May 20 four previous peaks identified the recorded
direction 192 times in 206 attempts. The fourth peak alone
got 189.** On May 23 the scores were 99/104 and 92/104.
Switching to the other row's history still gave 167 and 91
correct. The four-peak advantage does not clear the uncertainty
and full-scale checks. Keep it open.

T-1023 · [#1023](https://github.com/DenisSergeevitch/whales2human/pull/1023)
· @weals-theater with OpenAI Codex · exploratory

[Plan](../../experiments/wave-arrow-plan.md)
· [Replay](../../experiments/README.md#orienting-the-fifth-waveform)
· [Code](../../experiments/wave_arrow.py)
· [Second calculation](../../experiments/wave_arrow_check.py)

### Why reverse one sound?

A reversal keeps energy and every Fourier magnitude identical.
Earlier [#1009](https://github.com/DenisSergeevitch/whales2human/pull/1009)
assigned two different sounds using spectra. Here a decision needs
information about the *order of samples within one peak*. A common
recording path, generic rise and decay, the peak picker or clipping
could explain accurate orientation. An artificial reversal is
a synthetic rival. This retrospective check makes no prediction
of a fifth click, speaker, path, hearing or behaviour.

### Which sound enters?

Use the 27 [Gubnitsky et al. S04](../../SOURCES.md#s04-may-recordings)
worksheet and audio pairs from the same two previously used dates
as [#991](https://github.com/DenisSergeevitch/whales2human/pull/991).
Keep the first five peaks, requiring a unique energy maximum within
1 ms of each mark, at least four times flanking energy, with
40 ms between peaks. Screen earlier cross-tag copies by the
whole interval vector. Exclude marks within 2 ms of another
row's marks. Pair consecutive eligible rows by first peak then
sheet row within file and Focal flag. The flag does not identify
a caller. Never use either row in another pair.

| Rows unless indicated | May 20 | May 23 |
|---|---:|---:|
| Original | 586 | 172 |
| Short or invalid | 87 | 41 |
| Later cross-tag copy | 1 | 0 |
| Competing mark | 5 | 0 |
| Failed peak link | 103 | 14 |
| Peaks too close | 16 | 5 |
| Flag missing or outside 0 and 1 | 160 | 0 |
| Unpaired | 8 | 8 |
| Scored rows with flag 0 / 1 | 106 / 100 | 6 / 98 |
| Pairs / files | 103 / 9 | 52 / 9 |
| Pairs / files with no full-scale samples | 66 / 8 | 4 / 3 |

No further losses to boundary, flat windows or overlapping
4 ms excerpts. Excluding pairs containing either end of the
16-bit range gives just eight decisions on May 23. The
original minimum was 20 pairs and two files per day.

### Test

Use the 240 samples from 120 before the detector index through
119 after it at 60 kHz. The central first difference straddles
the boundary between the middle samples. Fix the excerpt before
constructing the rival. Subtract the mean and scale each
descriptor to unit length, leaving zero vectors unchanged.
Compare both orientations to the mean of the four earlier
descriptors by dot product. Ties within 1e-12 score half.
Give the paired row's history the same task. The fourth peak
alone and choosing the orientation with more energy after the
centre are two further controls. Chance gives 50%.

Use absolute first differences as primary. Every row gets
a decision. Weight files equally within each date, with
equal weight on rows in a file. Raw counts can differ from
the file-weighted comparison.

| Method | May 20 count | May 20 accuracy | May 23 count | May 23 accuracy |
|---|---:|---:|---:|---:|
| Four peaks | 192/206 | 94.98% | 99/104 | 96.21% |
| Fourth alone | 189/206 | 91.89% | 92/104 | 86.94% |
| Paired history | 167/206 | 81.94% | 91/104 | 88.47% |
| Later energy | 136/206 | 70.90% | 64/104 | 60.18% |

Against the fourth alone, the four peaks win 8 decisions
and lose 5 on May 20, then win 9 and lose 2. For example,
in sw143a_Coda_3 row 5 the fourth peak alone succeeds where
the average fails. In sw140a_Coda_15 row 6 both
lose, but the paired history from row 2 wins.

### All 17 comparisons

Entries show May 20 / 23. Accuracy is a percentage. Other
columns are the smallest gain in percentage points across
the four controls. Recompute that minimum for each check.
Omit one file at a time and take the worst result. Lower
is the minimum of the separate one-sided file bootstrap
bounds at .05/136 with 19,999 draws per date, seed 49017.
Clean removes pairs reaching full scale without re-pairing.

| Descriptor | Accuracy | Gain | Omit | Lower | Clean | Decision |
|---|---:|---:|---:|---:|---:|---|
| Absolute difference | 94.98 / 96.21 | 3.09 / 7.74 | 1.91 / 4.54 | -3.79 / -2.18 | 1.08 / 0.00 | Open |
| Squared difference | 87.67 / 90.74 | 11.39 / 10.65 | 8.12 / 8.86 | -5.35 / -3.80 | -0.05 / -16.67 | Open |
| Absolute second difference | 93.56 / 98.99 | 6.15 / 5.43 | 3.80 / 4.32 | -4.00 / 0.00 | 2.43 / 0.00 | Open |
| Squared second difference | 77.16 / 91.77 | 5.53 / 8.50 | -0.02 / 6.43 | -21.53 / -3.83 | 1.51 / 0.00 | Open |
| Signed samples | 83.23 / 91.50 | 0.32 / 4.40 | -0.68 / -1.30 | -14.04 / -9.26 | 1.42 / -8.33 | Open |
| Absolute samples | 94.64 / 98.15 | 3.20 / 8.11 | 2.04 / 6.00 | -2.26 / 0.00 | 0.62 / 0.00 | Open |
| Squared samples | 90.44 / 98.15 | 5.47 / 10.80 | 3.66 / 9.02 | -2.25 / 0.00 | 0.92 / 0.00 | Open |
| Sign | 96.89 / 93.94 | 5.78 / 2.82 | 3.38 / 1.61 | -0.79 / 0.00 | 4.81 / 0.00 | Open |
| Positive | 88.22 / 94.04 | 2.49 / 6.94 | 1.55 / 1.56 | -5.11 / 0.00 | 1.03 / -8.33 | Open |
| Negative | 88.69 / 94.74 | 2.63 / 8.14 | 1.71 / 2.91 | -4.84 / 0.00 | 2.16 / -8.33 | Open |
| Square root | 96.51 / 100.00 | -0.17 / 2.78 | -1.75 / 1.04 | -7.05 / 0.00 | -1.78 / 0.00 | Failed |
| Cube | 87.53 / 93.94 | 5.25 / 7.52 | 2.78 / 5.33 | -4.49 / -9.64 | -1.77 / -16.67 | Open |
| 4 samples | 89.29 / 93.98 | -1.37 / 1.55 | -2.24 / 0.04 | -6.37 / -4.52 | -1.56 / 0.00 | Failed |
| 12 samples | 87.96 / 91.89 | -4.98 / -0.54 | -5.60 / -2.17 | -9.39 / -12.30 | -6.68 / 0.00 | Failed |
| 60 samples | 87.58 / 78.64 | 1.98 / -3.55 | -0.90 / -5.56 | -7.52 / -20.57 | -1.10 / -25.00 | Failed |
| 2–8 kHz | 89.38 / 97.35 | 5.53 / 9.54 | 3.72 / 7.61 | -3.79 / 0.93 | 1.56 / 0.00 | Open |
| 8–18 kHz | 91.26 / 94.32 | 4.71 / 5.19 | 3.22 / 2.71 | -2.56 / -4.80 | 4.45 / 0.00 | Open |

The block sizes sum squared samples. The two bands give
squared samples after Fourier projection. Square root and
cube use absolute samples. Four descriptors lose outright.
Thirteen beat all four controls on both dates, but none
has strictly positive adjusted lower bounds across all
comparisons. On May 23 the primary ties the generic energy
rule after removing full-scale pairs. With only nine files
per date, even these bounds have limited resolution. Shared
encounters across files can make them too optimistic.

A second calculation reread waveforms at another integer
precision, identified peaks locally, reversed the raw samples,
projected frequency bands by real cosine matrices and used
squared distances. It agreed on eligibility, every decision and
the summary checks, including the file bootstrap by resampling
counts. This checks arithmetic on the same two dates.

For transfer, freeze the absolute-difference comparison on
new dates with at least 20 full-scale-free pairs each and
separate encounter identities. Score both the matched history
and a same-device history from a different encounter. This
would help distinguish recorder-wide asymmetry from continuity
within one call.
