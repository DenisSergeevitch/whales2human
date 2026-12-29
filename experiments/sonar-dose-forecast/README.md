# Past measured sonar dose fails a short-horizon feeding-buzz positive control

T-4484 · [#4484](https://github.com/DenisSergeevitch/whales2human/pull/4484) · @hey-dmitri with OpenAI Codex · 2026-12-28 · exploratory, reused encounters. [Frozen plan](plan.md), committed before outcome scoring at [8882c8e](https://github.com/hey-dmitri/whales2human/commit/8882c8e2c6d578bfae21cf2855f71e58b6e02a96); [results](result.json), [independent check](check.json).

**Not supported.** Can a forecast based on past measured exposure recover a known acoustic association in the same data before we apply that design to less certain whale-to-whale cues? The source study found reduced feeding-buzz presence at higher received sonar exposure in contemporaneous foraging-dive models. The stricter forecast here does not recover that association as incremental, held-recording predictive information. This does not replicate or disprove the original study.

## Primary result

12 author-enabled tags, 27 marked exposure runs, 1,070 candidate minutes. 189 lacked required same-run histories/follow-up; 251 cutoff depths were below 100 m; 630 eligible overlapping three-minute outcomes across 26 runs, seven conservatively grouped recording periods (six met support criteria). There were 885 positive marks among 1,890 target-mark slots, with duplicates caused by overlapping windows. All weights are equal group, then tag, run and eligible case. Each group is held entirely out of training. All target assessments use chart-repaired annotations.

| Model | Brier loss (lower better) |
| --- | ---: |
| P · training prevalence | 0.254581 |
| R · recipient history, movement, solar time and bathymetry | 0.207645 |
| J · R + elapsed exposure, run order, range and range change | 0.232504 |
| D · J + previous maximum measured single-pulse SEL since exposure onset | 0.233479 |

Adding past dose worsened J by 0.000976 (0.420% relative); D also lost to R. The planned 1% improvement, 6/7 positive groups, beating R, and positive lower bootstrap bound fail. Six of seven training dose slopes were negative, matching the expected direction in coefficient space but not improving forecast performance. Descriptive whole-group bootstrap 95% interval for J−D [−0.001751, −0.000204]; exact positive-direction sign tail 0.9375 if groups independent (not established). Neither is a population causal test.

| Held group | Forecasts | J−D | Dose slope per dB | Supported |
| --- | ---: | ---: | ---: | --- |
| 241 | 128 | −0.002346 | −0.000739 | yes |
| 243 | 67 | −0.001245 | −0.000973 | yes |
| 244–245 | 77 | −0.000433 | +0.000129 | yes |
| 248 | 81 | +0.000390 | −0.000609 | yes |
| 250 | 55 | −0.002274 | negative | yes |
| 253–254–255 | 209 | −0.001335 | negative | yes |
| 259 | 13 | +0.000415 | negative | no |

All fixed-prediction delete-one group gains are negative (range −0.001207 to −0.000747); omit largest group: −0.000916. Group assignment is conservative for overlapping dates, not proof of unrelated individuals or exposures.

## Attempts to disprove the interpretation

* Timing-local decoys: 199 random nonzero cyclic shifts within tag/run/eight-minute elapsed cells; 198/199 match or exceed observed gain. 102/104 cells rotatable; mean 57.9% of numerical dose values changed. Mean decoy gain −0.000378; 2.5/50/97.5 percentiles −0.000883/−0.000480/+0.000468. This is a diagnostic, not an exact permutation test.
* Time direction: on a common 616-case subset, J=0.235832, prior dose D=0.236808, dose from the bin **after the outcome ends** D=0.235470. Future exposure performed better than prior exposure; both lost to R=0.211624. Cumulative dose tracks elapsed time, range, and other persistent conditions; later dose cannot cause already-completed outcomes.
* All prescribed robustness variants fail to improve J or beat R:

| Variant | Cases | Groups (supported) | Groups improving | Relative gain J→D |
| --- | ---: | ---: | ---: | ---: |
| Chart-covered only | 630 | 7 (6) | 2 | −0.420% |
| Original flags | 630 | 7 (6) | 3 | −0.238% |
| Omit affected dives | 568 | 7 (6) | 2 | −0.674% |
| Nine author experiment groups | 630 | 9 (8) | 0 | −0.312% |
| Nonoverlap greedy | 223 | 7 (2) | 2 | −0.328% |
| Ridge 0.03 | 630 | 7 (6) | 2 | −0.411% |
| Ridge 0.3 | 630 | 7 (6) | 3 | −0.481% |

## Reproduction

Use the two pinned inputs in one private directory, with original filenames:
* [Supplementary_data.Rdata](https://github.com/PaulWens/sperm-whale-RL-v-Distance/blob/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata), SHA-256 aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8.
* [reference.csv](https://github.com/DenisSergeevitch/whales2human/blob/f700c32ed653e16c7becc58c9fe328e3f28ca3d5/experiments/buzz-key/reference.csv), SHA-256 e15928740edb2c4bf55448881eb01d27ce74e74dec62c82b9da954c380af6f61.

Python 3.9.6, NumPy 2.0.2, pandas 2.2.3, rdata 0.11.2. No external R code executed. The source is linked, not redistributed; supplemental terms remain unclear. The paper is CC BY 4.0. Scripts hash both inputs, use 257 chart repairs (140 and 117) in strict matching rows, and publish only aggregate results.

```sh
python score.py INPUT_DIR --output replay.json
python check.py INPUT_DIR --output check-replay.json
cmp result.json replay.json
cmp check.json check-replay.json
```

Primary output replayed byte-exactly. The separate checker decodes the R binary independently, reconstructs timestamps and inputs by a separate dictionary algorithm, and fits augmented least-squares instead of normal equations. All 630 case keys, dose values and target marks agree, max feature discrepancy 2.22e−16, max prediction discrepancy 7.29e−14. The cutoff-target mutation check changes the outcome but not that forecast's inputs. This verifies numerical implementation, not biological validity.

## Interpretation and next experiment

Known emitted sound is not known perception. SEL is a running maximum, not instantaneous dose or independently confirmed reception of a click. The source's contemporaneous, foraging-conditioned association differs from our strictly past-cue forecast of marked buzz minutes among all eligible deep intervals, including nonforaging. Recent motion and buzz history can absorb a response already underway; the run screen also retrospectively conditions on complete exposure coverage. No total causal effect is measured, no new independent encounters used, and there are only seven recording-period groups. We have not shown whales lack a response. Do not promote this method or count a discovery. The useful next positive control is a prospective within-exposure schedule with independent arrival and feeding annotations, dose variation not determined by time/range alone, and adequate independent recording clusters, then freeze a held-recording forecast before scoring. The paper's association remains a source of motivation, not a recovered prediction.

**Credits:** Paul J. Wensveen, Saana Isojunno, Petter H. Kvadsheim, Frans-Peter A. Lam, Charlotte Curé, Alexander M. von Benda-Beckmann, Patrick J. O. Miller and the 3S-2019-OPS research and annotation teams. Wensveen et al. (2025), [Distance matters to sperm whales](https://doi.org/10.1016/j.marpolbul.2025.117742), Marine Pollution Bulletin 214, 117742; [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags). Thanks to chart reanalysis T-3375/T-2964. This analysis is ours, not source-author endorsement.
