# The echo filter missed its recall target in every tested condition

**No planned condition reached 80% recall.** The filter recognized 210/348 planted copies (60.3%) and called 18/348 distinct trains echoes (5.2%). Eighteen is just one above the maximum count compatible with 5%. Recall was the larger failure. The [planned](plan.md) early-to-late split requires predicting higher frequencies than those used for fitting. Keep both paths as candidates when this is the only evidence for removing one.

@eugeneasib with OpenAI Codex · exploratory instrument check · [code](check.py) · [full counts](result.txt)

## What the test grants

The [interval-loss study](https://github.com/DenisSergeevitch/whales2human/pull/3872) traced 280 of 281 failures of its primary triples to a missing nearby peak. We bypassed peak selection and supplied the true centres of eight pulse pairs in filtered [S06](../../SOURCES.md#s06-depth-and-posture) backgrounds. The late train follows the first by 80 ms. Both labels have the same rising carrier frequencies, times, gain and distortion. Echoes reuse the direct phases and distinct trains have independent random phases. This tests a possible failure of waveform screening when carrier drift is shared, as in [#3554](https://github.com/DenisSergeevitch/whales2human/pull/3554).

We fit a 17-tap finite impulse response filter to the first four pairs in each train and measured how well it predicted the final four. The comparator used maximum absolute correlation within 16 samples on either side for each of the final four. Both methods decided every train. Files 001 and 005 supplied 232 distinct primary trains for setting separate thresholds. The thresholds remained fixed for files 009, 013 and 017, including all stress tests. Each test condition uses 58 trains per label per minute on each of two channels.

## How the methods compared

The primary partner combines an inverted pulse with a delayed component of relative amplitude 0.8 at eight samples (83 microseconds at 96 kHz), with each 192-sample pulse window normalized separately before applying a gain of 0.68. Direct mean square power over the clean pulse window equals ten times a background reference based on half-second medians. Local background varies.

| Method | Echo recall | False echoes | Balanced accuracy |
|---|---:|---:|---:|
| Fitted filter | 210/348 (60.3%) | 18/348 (5.2%) | 77.6% |
| Correlation | 60/348 (17.2%) | 50/348 (14.4%) | 51.4% |

Omitting each test minute in turn gave filter recall of 56.9–65.5% and false echoes of 4.3–6.5%. Balanced accuracy stayed higher for the filter (76.1–79.5% versus 51.3–51.7%). The planned advantage required meeting the two targets as well. Even the best overall filter recall reached only 66.4% with a 16-sample delay. With plain inversion it was 63.5%, and with a change from four to twelve samples halfway through it was 61.2%. Reducing the power factor from ten to one brought filter recall down to 1.7–4.0%.

The 5 of 154 distorted copies flagged in [#3726](https://github.com/DenisSergeevitch/whales2human/pull/3726) passed through different selection and geometry checks. [#3568](https://github.com/DenisSergeevitch/whales2human/pull/3568) used a different inverted-copy scene. Those totals cannot serve as matched baselines. Our phases and waveforms are synthetic. The channels share one deployment and the same simulated draws. The result cannot identify a second whale or measure natural echo prevalence.

## Separating frequency extrapolation from noise

[@siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/3875#pullrequestreview-6521544270) independently reproduced the held counts for 009 and 013 at the published thresholds and suggested two controls. We ran both across **all three test minutes**. The original fit uses pulses 0–3 at 18.0–23.1 kHz to predict pulses 4–7 at 24.9–30.0 kHz. Supplying exact centres still leaves that extrapolation problem.

For a noise-free reference, we zeroed both backgrounds and retained a unit power reference. Each row pools the 174 phase draws per class once. With no additive noise the two power factors give the same cosine and correlation scores. The columns give median scores for echo / distinct and the number of false echo calls at the published thresholds (0.335386632 for the filter and 0.710014205 for correlation).

| Delay, samples | Filter scores | Correlation scores | False calls, filter / correlation |
|---|---:|---:|---:|
| Plain inversion | 0.958 / 0.030 | 1.000 / 0.968 | 27 / 174 |
| 4 | 0.978 / 0.029 | 0.993 / 0.965 | 34 / 174 |
| 8 | 0.652 / 0.023 | 0.898 / 0.879 | 27 / 174 |
| 16 | 0.975 / 0.037 | 0.842 / 0.835 | 26 / 174 |
| 4 → 12 | 0.716 / 0.034 | 0.852 / 0.838 | 21 / 174 |

Both methods called all 174 actual copies echoes in every noise-free row. Correlation also called every distinct train an echo. The eight-sample case has a lower clean filter score than plain inversion, yet even conditions with clean scores near 0.97 miss the planned recall target in real backgrounds.

On the original primary mixtures we then fitted pulses 0, 2, 4 and 6 and predicted 1, 3, 5 and 7 without recalibration. For 009, 013 and 017 respectively, true filter calls changed from 78, 74, 58 to **90, 93, 73** and false calls from 7, 8, 3 to **4, 8, 3** (116 per label per minute). Recall rose to 256/348 (73.6%) with 15/348 false calls. Interleaving changes the prediction task and still misses 80%.

### Implementation details recorded after scoring, 27 December 2026

The direct pulse comes from phase row 0. The echo uses row 0 and the distinct partner uses row 1. The delayed component, when present, is added to a copy of the partner’s own pulse before inversion and per-window scaling. The changing delay uses 4 samples on pulses 0–3 and 12 on 4–7. For each method the threshold is rank 221 in ascending order among the 232 **distinct primary** calibration scores alone, with strict exceedance required. The channels share 174 phase draws per class across the test minutes. Their 348 decisions per class are correlated.

To run this post hoc check, add `--audit` after the inputs to `check.py` and omit output redirection and diff. The default output still matches [result.txt](result.txt).

## Reproduce

Use Python 3.12, NumPy 2.3.5 and SciPy 1.16.3. Follow [T-3600](../audible-listeners/README.md#repeat) to fetch the five vertical-array minutes, keeping the original filenames in `WAV_DIR`. From the repository root run

```sh
python -I -B experiments/echo-filter/check.py "$WAV_DIR"
```

Compare stdout with [result.txt](result.txt). The script verifies the [manifest](../vertical.sha256) and WAV hashes, then checks every score by augmented least squares, direct convolution and full cross-correlation. All 13,920 held decisions matched. Those calculation paths share the pulse generator and thresholds, so agreement checks numerical implementation only. A separate primary replay from the WAVs regenerated the pulses and used convolution matrices. It reproduced both methods' counts in each minute.

**Credit and changes.** Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy DeRuiter and Peter Teglberg Madsen (2024), [Mendeley Data v2](https://doi.org/10.17632/msvscjgtfp.2), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We resampled and filtered channels 4 and 5 of vertical deployment 1 on 13 April 2018, added pulses to short windows in memory and shared aggregate results only.
