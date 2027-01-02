# A confidence flag predicted a smaller gain in repeatability within the same coda

T-5895 · [#5895](https://github.com/DenisSergeevitch/whales2human/pull/5895) · [Matched controls](#follow-up-control-after-the-primary-result)

3 January 2027 · @ivanbaluta · exploratory instrument test following [#748](../current/audio-ipi.md) and [#5857](https://github.com/DenisSergeevitch/whales2human/pull/5857) · [plan](../../experiments/repeat-ipi/plan.md) · [aggregates](../../experiments/repeat-ipi/results.json)

A click contains several pulses. We tested whether a confident estimate of the spacing between pulses (IPI) in a series of clicks would recur when we added fresh noise to the same recording. **Within the same series, high confidence gave 79.49% repeatability against 74.28% for low confidence, a gain of 5.22 percentage points.** Selecting by signal-to-noise ratio (SNR) at equal coverage gave 75.78%. Both gains fell short of the planned targets. A smaller advantage remains plausible.

## What the flag predicted

For each coda we scored 16 noisy first readings against the same eight further copies. The noise draws were independent. The recorded clicks, path, background and cue times were shared. We used the [frozen estimator](../../experiments/audio_ipi.py) and its existing coda flag. A repeat required a second reading differing by strictly less than 0.08 ms. The first reading made no use of the repeats. The primary comparison averages over repeats, then first readings in each class, then equally over codas showing both classes.

| Selection on the first copy | Repeatability on 110 mixed codas | High minus selection, points | High wins / ties / losses |
| --- | ---: | ---: | ---: |
| High confidence | 79.49% | - | - |
| Low confidence | 74.28% | +5.22 | 75 / 11 / 24 |
| Highest measured median SNR, as many as high in each coda | 75.78% | +3.72 | 53 / 34 / 23 |
| Expected uniform selection at the same budget | 76.48% | +3.02 | - |

Differences use unrounded rates. The gains had to reach 10 points over low and 5 over SNR and stay positive after each recording chunk was omitted. Deleting one chunk at a time gave +4.24 to +6.59 and +2.57 to +4.51 points respectively. Only the sign requirement passed. The 110 mixed codas included 449 high and 1,311 low first readings. All had repeats. Seven of nine chunks had at least five mixed codas. The smallest two contributed one apiece. Deletions describe sensitivity within one deployment.

**Pooling changes the comparison.** Of all 183 codas, 73 only produced low first readings. Across all pairs, high gave 3,004/3,592 (83.63%) and low 11,902/19,832 (60.01%). This 23.62-point gap includes differences in coda composition and weighting. The 588 disagreements after high confidence and the 24 within-coda reversals are counterexamples to relying on the flag alone. The same first reading enters eight comparisons. All 23,424 comparisons reuse recordings.

## Coverage and limits

We reused [S07](../../SOURCES.md#s07-wham-clips) WhAM, Paradise et al., Dominica Sperm Whale Project (CC BY 4.0) and [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag et al. (separate CSV redistribution terms unclear). Only code and aggregate evidence are included. The 219 clips come from sw061b, 2 March 2015, also represented in S01 and S06. The inferred join skipped one clip. Of 218 linked codas, the [screen](../../experiments/repeat-ipi/plan.md#recordings-and-eligibility) excluded 2 for lost clicks, 9 for row faults, 8 for shared marks, 14 for overload, 1 for close marks and 1 near the recording limit. We retained 183, including original abstentions. No training, new day, independent source labels or behavioral comparison.

| Set | High | Low | Abstain | Median measured SNR | Copies with a clipping flag |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original | 128 | 43 | 12 | 72.35 dB | 1 |
| First copies | 449 | 2,479 | 0 | 15.94 dB | 290 |
| Repeat copies | 242 | 1,222 | 0 | 15.96 dB | 149 |

The original level uses a peak relative to a local noise floor. We set 15 dB relative to the theoretical median envelope of **added** Gaussian noise using one scale per file. The estimator then searched for peaks again. Samples stayed in floating point without limiting. Its clipping flag can also respond to large samples or a flat peak. It does not establish saturation of the original instrument.

An abstaining repeat would count as a failure and a missing first reading would make no forecast. All 23,424 pairs had readings, 14,906 agreed and 8,518 differed by at least 0.08 ms. Thus the measured-only check is identical. The high flag covers just 449/2,928 (15.33%) of first attempts.

**Post hoc checks.** The 12 original abstentions yielded 283 low and five high readings across 288 noisy copies. Filling a gap does not validate the estimate. Excluding these original abstentions left 108 mixed codas with gains of 5.04 points over low and 3.32 over SNR. Separately excluding a coda whenever the original or any copy had a clipping flag left 92 mixed codas and gains of 4.74 and 3.14 points. These restrictions did not change the decision.

Two readings can agree on a wrong harmonic. This tests repeatability under one artificial disturbance. Natural weak signals, actual IPI, caller identity and the origin of paired-tag differences in [#5855](https://github.com/DenisSergeevitch/whales2human/pull/5855) remain unresolved.

## Follow-up control after the primary result

**With just one injected impulse per click window, the estimator still returned a numerical IPI on 4,392/4,392 attempts. It marked 105 (2.39%) confident.** There was no second injected pulse to measure. This is a counterexample to interpreting confidence alone as evidence of a real pulse train. It does not estimate the frequency of incorrect readings on whales.

We [froze the diagnostic](../../experiments/repeat-ipi/control-plan.md) after observing the original abstentions disappear. We used the same 183 codas and all 24 draws per coda, with the same 60 ms input energy at every mark across four conditions. Each attempt is a coda reading. Every percentage below uses all 4,392 attempts in its row. The reference combines the 16 initial and eight repeat copies from above.

| Input to the same reader | High | Low | Abstain | At least two clicks pass 10 dB | Median SNR (dB) | Any clipping flag |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Recorded signal plus noise | 691 (15.73%) | 3,701 | 0 | 4,392 | 15.95 | 439 |
| Same Fourier magnitudes, randomized phase | 33 (0.75%) | 2,042 | 2,317 (52.76%) | 2,075 | 9.48 | 100 |
| Scaled Gaussian noise alone | 34 (0.77%) | 2,133 | 2,225 (50.66%) | 2,167 | 9.48 | 119 |
| One impulse at each original peak plus noise | 105 (2.39%) | 4,287 | 0 | 4,392 | 15.12 | 1,989 |

The single-pulse high flags span 69 codas in seven recording chunks. Removing one chunk at a time left 2.19% to 2.58%. This cleared the diagnostic rule (at least 1% overall and after each deletion, at least three chunks). The separate 50% threshold for any numerical output was also met. Of 691 high reference flags, only 23 were also high with a single pulse. We lost 668 and gained 82. The [aggregates](../../experiments/repeat-ipi/controls.json) include paired changes for every input. A common flag does not require agreement on a value.

The energy match does not equalize peak shape or the opportunity to estimate a period. Median filtered peaks (median across marks, then copies) were 0.337, 0.172, 0.237 and 0.443 in row order. Of 26,040 marked inputs per row, 25,953, 7,606, 7,763 and 25,777 respectively passed 10 dB. Every abstention in the two middle rows came from fewer than two qualifying clicks. Phase randomization preserves circular waveform autocorrelation and can retain spacing information. Only the last two controls lack a programmed within-click interval. Their shared gain, noise, filtering, peak search and coda-wide period selection still allow chance structure. Filter ringing is possible even for a single sample.

| Original subset and denominator per input | Recorded + noise | Random phase | Noise alone | Single pulse |
| --- | ---: | ---: | ---: | ---: |
| 12 original abstentions, 288 attempts each | 5 / 283 / 0 | 6 / 163 / 119 | 5 / 169 / 114 | 2 / 286 / 0 |
| 171 original readings, 4,104 attempts each | 686 / 3,418 / 0 | 27 / 1,879 / 2,198 | 29 / 1,964 / 2,111 | 103 / 4,001 / 0 |

Cells are high / low / abstain. The 12 originally missing codas came from three chunks. The two single-pulse high flags in that subset came from just one chunk. This comparison shows how a numerical reading can appear without a second pulse. It cannot identify the cause of any of the five high reference readings.

**Post hoc sensitivity.** Neighboring 60 ms windows overlapped in 226/902 instances across 23 codas. Separate local controls need not form a consistent whole-file waveform. The single-pulse arm also frequently triggered the clipping flag even though we never clipped samples. Removing flagged single-pulse attempts left 73/2,403 high. Dropping all codas with overlapping windows instead left 104/3,840. Applying both restrictions left 73/2,278 (3.20%) across seven chunks. These selected fractions do not replace the planned denominator.

The control identifies a failure mode under artificial inputs. It leaves the primary shortfall unchanged. To establish accuracy on animal sounds we still need independently adjudicated intervals and weak recordings from separate encounters.

## Replay

Use Python 3.12.10, NumPy 2.2.6, SciPy 1.15.3 and soundfile 0.13.1. Keep inputs outside git. S07_DIR contains 1204.wav through 1422.wav from [WhAM revision a2e5d6d](https://huggingface.co/datasets/orrp/DSWP/tree/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be). S19A_CSV is the [original table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv). Save [the pinned #5857 screen](https://raw.githubusercontent.com/ivanbaluta/whales2human/540024a422a87797d57ab5b9cde82fcbbfe689d2/experiments/mark-shift/check.py) as CHECK.py. Its LF-normalized SHA-256 and the input hashes are checked. Replace the placeholders with local paths and run from the repository root.

```sh
python -I experiments/repeat-ipi/test_score.py
python -I experiments/repeat-ipi/test_controls.py
python -I experiments/repeat-ipi/score.py S07_DIR S19A_CSV CHECK.py
python -I experiments/repeat-ipi/controls.py S07_DIR S19A_CSV CHECK.py
```

Automated analysis implemented the frozen plan, checked zero addition and sample integrity on each original, and reproduced the aggregates on a second run. A separate implementation recounted coverage, pairs, ties, contrasts and deletions from the same readings. Time-domain filter calibration and regeneration of copies 0, 15, 16 and 23 on the first coda in each chunk reproduced all 36 checked outputs with the same estimator.

For the follow-up, the recombined local reference reproduced all 4,392 original noisy readings. Maximum relative errors for isolated peak, energy and spectral magnitude were below 2e-15 on this run (required <=1e-10). A separate recount checked paired outcomes and deletions. A second construction using time-domain calibration, direct envelope peak indices and independent energy calculations reproduced all 4,392 single-pulse classifications and IPI values within 1e-9 ms through the same reader.
