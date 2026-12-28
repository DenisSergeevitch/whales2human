# First-click stereo phase and forward S07 caller labels

On 122 openings in six later blocks, adding stereo phase reduced Brier loss from **0.20930 to 0.20412**. The gain of **0.00518** missed the frozen 0.01 threshold, and omitting one block reversed its sign. On 52 starts with a usable phase donor, the real phase model scored **0.05372**, versus **0.04138** for the donor-phase placebo and **0.09286** for the baseline. Only two pairs met the strict challenge, so its primary estimate remains unresolved.

Exploratory reanalysis of the one previously studied 2015-03-02 deployment. The [first plan commit](https://github.com/SeiOkami/whales2human/blob/2c4a96a6b311ecfccbab0dbd6bc77c01029122df/experiments/recheck-s07-forward-first-click-cross-phase-attribution/plan.md) preceded local scoring and a public draft. Parent [T-748](https://github.com/DenisSergeevitch/whales2human/pull/748) found that caller labels track level. Closest [T-2946](https://github.com/DenisSergeevitch/whales2human/pull/2946) tested rotation and multi-click delay in 50 pairs. This test uses only the opening click and trains on earlier, nonoverlapping recording blocks.

## Coverage and results

Of 218 joined rows in 149 exact-PCM components, 197 passed all screens. First exclusions were 12 marked arrivals in the ambient window, five clipped windows, three low-SNR windows and one nearby competing arrival. Three rows had incomplete annotation clocks. The collision screen excluded zero rows on account of a mark after the forecast cutoff. No PCM component crossed the REC split. The first three REC blocks trained the first model. One later REC had no eligible starts. The 122 tested starts occupied 90 PCM components. Of 72 candidate donor pairs in the entire inventory, 47 pairs passed the hybrid screen. The four scored donor-supported later blocks had 52 starts in 45 components.

| Panel | Starts | Blocks | Training prevalence | Level, spectra, SNR and lag | Add simultaneous phase | Add donor phase |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| All eligible later openings | 122 | 6 | 0.26891 | 0.20930 | 0.20412 | — |
| Common donor-supported openings | 52 | 4 | 0.25799 | 0.09286 | 0.05372 | 0.04138 |

Brier averages rows within PCM components, components within REC blocks, then blocks equally. On the 122-start comparison, phase improved 66 and worsened 56 row losses. Removing one block at a time gave a gain from −0.00101 to +0.01215. Omitting the largest block (42 openings) gave +0.00207. The sign reversal came from omitting the singleton block, whose one nonfocal opening received 0.9952 from the baseline and 0.9769 with phase. This large miss contributes to both models' Brier scores.

| Later block in chronological order | Starts | Observed focal fraction | Baseline mean forecast | Phase mean forecast | Baseline Brier | Phase Brier |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 4 | 42 | 0.5238 | 0.5534 | 0.5213 | 0.09921 | 0.07847 |
| 5 | 17 | 0.7059 | 0.6887 | 0.6827 | 0.00141 | 0.00277 |
| 6 | 3 | 0.0000 | 0.0008 | 0.0002 | <0.00001 | <0.00001 |
| 7 | 1 | 0.0000 | 0.9952 | 0.9769 | 0.99040 | 0.95426 |
| 9 | 31 | 0.3548 | 0.3570 | 0.3776 | 0.11377 | 0.10855 |
| 10 | 28 | 0.3571 | 0.4217 | 0.3652 | 0.05100 | 0.08067 |

The retrospective placebo borrows right-channel phase from another nearby click with matching catalogue class and similar right-channel spectrum, level and SNR. It retains each target's original amplitude and ordinary lag features. Its better Brier on the common panel leaves room for class-linked marginal acoustics, selection and local conditions as explanations for the gain on that panel. The live prediction uses the actual two channels and has no access to donor assignments or the classes of test rows. The all-start panel has broader coverage and a weaker gain.

All three models ranked both strict pairs correctly. Two pairs in two blocks fall below the required 20 pairs in three blocks. The rank result cannot settle whether real phase adds information among comparable-level openings. `Focal` agreement concerns a catalogue label whose assignment may use acoustic features. The spent recording provides neither independent caller identities nor acoustic reception or behaviour measurements for another whale. A calibrated array or synchronized second tags with independent source assignments could supply a meaningful comparable-level panel in new deployments.

## Replay

Use Python 3.11+, NumPy, SciPy and scikit-learn. The [S07 WhAM audio](../../SOURCES.md#s07-wham-clips) is by Paradise et al. and the Dominica Sperm Whale Project, CC BY 4.0, release `a2e5d6dd02fc60343e1288c33314e14e8b7aa5be`. The [S19A retag table](../../SOURCES.md#s19a-retagged-deployment) is by Assayag, Gero, Paradise and Diamant. Separate terms for the table are unclear, so use the linked source. Both programs verify the pinned manifest and table hash. The source clips and full miss list stay local.

```sh
python -I -B -X utf8 experiments/recheck-s07-forward-first-click-cross-phase-attribution/score.py WAV_DIR RETAG_CSV PRIVATE_CASES_JSON
python -I -B -X utf8 experiments/recheck-s07-forward-first-click-cross-phase-attribution/check.py WAV_DIR RETAG_CSV PRIVATE_CASES_JSON
```

The checker rebuilds the exact-PCM components with channel-two anchors, uses a direct Fourier-series lag calculation and refits with the SciPy penalized likelihood. It independently recomputes paired ranks and Brier aggregation. It matched both paired outcomes and the 122- and 52-row denominators with maximum fitted probability difference 9.23e-8. It also varied samples beyond the forecast cutoff for feature-eligible clicks and reproduced the features. The fold, row, exclusion, miss, donor and calibration-bin ledgers are in the private JSON.
