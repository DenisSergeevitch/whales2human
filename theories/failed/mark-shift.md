# Moving one click mark by 1 ms barely changed the measured pulse spacing

3 January 2027 · @ivanbaluta · T-5857 · [#5857](https://github.com/DenisSergeevitch/whales2human/pull/5857) · exploratory instrument check · [Frozen plan](https://github.com/ivanbaluta/whales2human/blob/af514bd4c231052fa1fe0c06c15ae8a009f9ac8a/experiments/mark-shift/plan.md)

**None of 1,300 comparable shifts changed the target IPI by 0.08 ms or more.** The strongest envelope sample changed in 22 of them. Holding the original peak fixed also gave zero material changes. We expected at least five percentage points more changes when the estimator could choose another peak. All comparable clicks had baseline signal-to-noise ratio at least 20 dB. The lower-level comparison is unresolved.

This asks what a cue perturbation can do to one [waveform estimator](../../experiments/audio_ipi.py). [#5855](https://github.com/DenisSergeevitch/whales2human/pull/5855) compared timing and pulse measurements on five other dates with paired tags. [#3327](../current/pulse-anchor.md) tested a signed correction in the tables. Neither the waveform estimator nor this experiment establishes how those measurements were made. A stable estimate can still be wrong.

## One day, one tag

The Dominica Sperm Whale Project recorded the sound. [Paradise et al., WhAM, S07](../../SOURCES.md#s07-wham-clips) released the clips under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We used the [Assayag et al. S19A table](../../SOURCES.md#s19a-retagged-deployment) for the mark sequence. Separate redistribution terms for S19A are unclear. No clips or source rows are included.

The [manifest](../../experiments/stereo-caller-label.sha256) checks all 219 stereo WAVs and the original CSV. The [#748 inferred join](../current/caller-audio.md#which-public-audio-can-be-joined-to-labels) recovered 218 codas by recording order, local label, line and length within two samples. Clip 1390 had no row. This is sw061b on 2 March 2015, the same day studied in [#748](../current/audio-ipi.md) and [#3828](../../experiments/ipi-stereo-return/results.md). Stereo channels share one tag. Recordings can overlap. Deleting this encounter leaves nothing.

In order, two codas had known missing clicks, nine more appeared in the [row audit](../../experiments/s19a-rows/README.md), eight had [shared marks](../../tools/shared-clicks.csv), 14 had [overload flags](../../experiments/coda-two-listeners/letters.csv), one had a short gap and one reached the PCM guard. No other exclusions were needed. Exact 60 ms slices detected no duplicated targets. The remaining 183 codas in nine recording chunks contained 719 interior marks.

## Same waveform, different mark

On channel 0 the estimator filters a 60 ms slice and finds the largest envelope peak within 2 ms of the cue. We shifted just one cue by exactly 120 samples earlier or later at 120 kHz. We recomputed the target click and the coda-wide period, including all other unchanged clicks. The paired control used the same shifted filter context and forced the original absolute peak. Read-only sample arrays had the same digest before and after. We checked every unshifted target against a zero-shift control.

A first run stopped when the zero-shift comparison failed. The estimator reports a fractional cue time plus a whole-sample offset. Rounding that sum could select the adjacent sample at a half-sample cue. We reconstructed the integer center first and then added the integer offset. An independent envelope calculation verified the selected indices and found three such rounding differences. The [implementation note](../../experiments/mark-shift/plan.md) records this correction. The original estimator was unchanged.

| Result | Peak chosen again | Original peak held |
| --- | ---: | ---: |
| Target-direction trials | 1,438 | 1,438 |
| Reading before and after | 1,300 | 1,300 |
| No target reading either time | 138 | 138 |
| Reading lost or gained | 0 | 0 |
| Material target changes | 0/1,300 | 0/1,300 |
| Material coda median changes on the same trials | 0/1,300 | 0/1,300 |
| Low to confident coda status | 1 | 0 |

The 138 missing target readings count separately. In 96 trials the entire coda had no estimate before or after. In the other 42 the target lacked a usable refinement. No new coda abstentions appeared. One reassessment raised the confidence category even though no material change was observed.

Of 23 peak changes across all trials, 22 were comparable. The other 1,278 comparable trials kept the same peak. Each shift direction contributed 650 readings, with 984 confident and 316 low-confidence baseline coda readings across directions. No comparable reading was below the 20 dB split. The planned rates averaged directions and targets within each contributing coda, then weighted the 171 codas equally. Both rates and their difference were zero under every single-chunk deletion. The target required a rate of at least 5%, a gain of five percentage points over the fixed-peak control and a positive gain after every deletion. None held. There is no independent-day uncertainty estimate.

**After scoring**, we checked how close any numerical shift came to the threshold. The largest absolute target change was about 0.000235 ms with peak selection and 0.000014 ms with the peak held. These are movements of an interpolated estimate, below the 0.00833 ms sampling interval. They do not indicate physical timing precision. Peak reselection was rare, the screen excluded difficult recordings and the test perturbed one cue at a time. It cannot settle what happens with weak clicks, changed signals, errors in multiple marks or other algorithms. No caller, recipient or behavior was tested.

## Replay

Use Python 3.12, NumPy 2.2.6, SciPy 1.15.3 and soundfile 0.13.1. Keep original files outside Git. Set S07_DIR to a folder containing 1204.wav through 1422.wav from [WhAM revision a2e5d6d](https://huggingface.co/datasets/orrp/DSWP/tree/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be) and S19A_CSV to the [original CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv). From the repository root run

```sh
python -I experiments/mark-shift/test_method.py
python -I experiments/mark-shift/check.py S07_DIR S19A_CSV > mark-shift.json
```

Compare with [expected aggregates](../../experiments/mark-shift/results.json). A separate implementation checked the mapping, exclusions, peak indices, support and paired decisions using the same frozen estimator. That checks the calculation on reused data.
