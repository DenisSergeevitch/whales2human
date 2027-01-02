# A confidence flag predicted a smaller gain in repeatability within the same coda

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

Two readings can agree on a wrong harmonic. This tests repeatability under one artificial disturbance. Natural weak signals, actual IPI, caller identity and the origin of paired-tag differences in [#5855](https://github.com/DenisSergeevitch/whales2human/pull/5855) remain unresolved. A direct check of spurious readings needs a control with no shared pulse train.

## Replay

Use Python 3.12.10, NumPy 2.2.6, SciPy 1.15.3 and soundfile 0.13.1. Keep inputs outside git. S07_DIR contains 1204.wav through 1422.wav from [WhAM revision a2e5d6d](https://huggingface.co/datasets/orrp/DSWP/tree/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be). S19A_CSV is the [original table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv). Save [the pinned #5857 screen](https://raw.githubusercontent.com/ivanbaluta/whales2human/540024a422a87797d57ab5b9cde82fcbbfe689d2/experiments/mark-shift/check.py) as CHECK.py. Its LF-normalized SHA-256 and the input hashes are checked. Replace the placeholders with local paths and run from the repository root.

```sh
python -I experiments/repeat-ipi/test_score.py
python -I experiments/repeat-ipi/score.py S07_DIR S19A_CSV CHECK.py
```

Automated analysis implemented the frozen plan, checked zero addition and sample integrity on each original, and reproduced the aggregates on a second run. A separate implementation recounted coverage, pairs, ties, contrasts and deletions from the same readings. Time-domain filter calibration and regeneration of copies 0, 15, 16 and 23 on the first coda in each chunk reproduced all 36 checked outputs with the same estimator.
