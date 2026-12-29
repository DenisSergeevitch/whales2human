# Short-coda fragments fail to predict beyond the longest training coda (T-4022)

27 December 2026 · @hey-dmitri / OpenAI Codex · [#4022](https://github.com/DenisSergeevitch/whales2human/pull/4022). [Frozen plan](plan.md), commit `c71d3a7e6588c57dda001e78b83021c327db982c`.

**Verdict: failed the prespecified short-to-long transfer test.** A model of local ordered gap transitions learned exclusively on 4–5-click codas predicts later portions of longer calls worse than simple pace persistence and worse than a model that uses the preceding gap's absolute duration and the opening pace. It also fails to beat the shuffled-order control. This rules out a particular statistical model under this transfer design, not compositionality or language.

Sharma et al. (2024), [Contextual and combinatorial structure in sperm whale vocalisations](https://doi.org/10.1038/s41467-024-47221-8), establish combinatorial aspects of the coda repertoire. This is different: can a local fragment statistic generalize to a click position longer than any training call? [T-1374](../../theories/current/inner-clock.md) had found that even long calls maintain pace and that a last-gap forecast did not improve Dominica; T-1291 asked about the opening/closing tempo. Here there is no completed rhythm label, duration or count supplied to the model. The [data source S01](../../SOURCES.md#s01-dominica-dialogues) is the same catalogue previously used in #3959, #4019 and other project research.

## Methods and replay

Download the original [DominicaCodas.csv at 7228c8e](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv) separately; source SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`. Original collection and annotations by Shane Gero and the Dominica Sperm Whale Project; release by Sharma et al./Project CETI. Link only; no source rows redistributed. Python 3.9.6 / NumPy 2.0.2 used. From this directory:

```sh
python3 score.py /path/to/DominicaCodas.csv --output reproduced.json
python3 check.py /path/to/DominicaCodas.csv reproduced.json
```

[Result JSON](result.json) · [independent checker](check.py) · [verified output](check.json). The independent scalar implementation re-derives all 779 gap predictions (4,674 model predictions), checks 1,470 sampled probability/metric quantities and 2,052 aggregate quantities (including paired date-bootstrap and leave-one-out calculations), and verifies the gate and source fingerprint. Initial checker used the wrong nesting for the date JSON; fixed that indexing error before the successful recount. No score, model, threshold or plan changed.

Of 8,719 input rows, 698 excluded: 12 flagged key, 118 outside 4..10 clicks, 556 NOISE, 10 invalid gaps, two exact duplicate timing vectors within date and count. Unused sets: 869 eligible long historical codas and 3,198 later short codas. The fit is on 3,670 earlier 4–5-click codas (475 four-click, 3,195 five-click, 6,865 prediction windows; 82 dates). Score 284 later 6–10-click codas on 13 dates; one of the 14 candidate dates has no eligible long coda. 779 next-gap opportunities at positions 5 or later (numbering gaps from one), all past the longest training call. All are conditional on a next gap being annotated. No abstentions. Maximum test date 2015-03-31 has 52 codas; each date is equally weighted. No independent or reserved collection; 2014–2016 dates were used elsewhere, including #4019.

Each gap ratio relative to its immediate predecessor falls into one of five predeclared bins: less than 0.5, 0.5–0.8, 0.8–1.25, 1.25–2, or at least 2. Edges in upper bin. We predict probabilities using only the completed prefix, with identical training windows and fixed hierarchical smoothing for all ordered models. The shuffled control averages 16 fits after independently permuting every short coda's gaps. Its per-coda gap inventory and mathematical shared-gap dependence remain; order is destroyed. Fixed flat-pace control assigns 90% probability to the middle ratio bin and 2.5% each to other classes. All comparisons use the same test gaps. See the plan for every constant.

## Results

Mean negative log2 probability of observed class (bits per gap); average within coda then date, with equal date weighting. Lower is better.

| Model | Primary loss | Top-one accuracy |
| --- | ---: | ---: |
| Fixed even-pace control | 1.31702 | 77.47% |
| Last gap's absolute duration (tempo) | 1.52929 | 77.47% |
| Tempo + offset from prefix median | 1.61023 | 77.47% |
| Shuffled-order fragment | 1.62308 | 54.36% |
| Ordered local fragment | 1.65711 | 76.66% |
| Global ratio frequency | 1.80377 | 77.47% |

Prespecified paired comparisons (rival loss minus ordered fragment loss; positive would favor fragment):

| Rival | Gain, bits | 95% date-bootstrap interval | Dates gain positive | Leave-one-date-out range |
| --- | ---: | ---: | ---: | ---: |
| Tempo | -0.12782 | -0.21075 to -0.02810 | 2/13 | -0.15926 to -0.11211 |
| Prefix median | -0.04687 | -0.07371 to -0.02269 | 3/13 | -0.05151 to -0.03762 |
| Even pace | -0.34009 | -0.58483 to -0.07163 | 4/13 | -0.41966 to -0.28822 |
| Shuffled fragment | -0.03403 | -0.24832 to +0.17189 | 6/13 | -0.07687 to +0.03651 |

The gate needs at least +0.10 bits per gap against all four rivals and positive lower intervals. All four point estimates are adverse, three intervals are wholly adverse. Even the weaker global-frequency baseline is not reliably beaten (+0.14666, -0.06817 to +0.39379). A lower top-one accuracy for shuffled does not establish ordered predictive superiority: the frozen metric is probabilistic log loss, not accuracy, and shuffled's probabilities are slightly better calibrated here.

## Planned diagnostic panels

| Panel | Codas / gaps / dates | Even pace | Prefix | Ordered | Shuffled |
| --- | --- | ---: | ---: | ---: | ---: |
| First unseen gap | 284 / 284 / 13 | 0.8577 | 1.2109 | 1.2470 | 1.5686 |
| Nonfinal unseen gaps | 236 / 495 / 13 | 0.6616 | 1.0078 | 1.0456 | 1.6769 |
| Already even prefix | 103 / 274 / 13 | 1.2138 | 1.4792 | 1.5096 | 1.5648 |
| Already uneven prefix | 187 / 505 / 12 | 1.8173 | 1.9702 | 2.0195 | 1.7826 |

Prefix-even and prefix-uneven codas may overlap because the classification changes with each gap. Even pace beats ordered in all four panels. No click-count stratum has ordered fragment better than fixed even pace; six-click calls are an exception for comparison to prefix, but the shuffled control substantially beats ordered (1.3422 versus 2.3909) there. These are descriptive diagnostics and not independent tests. Key 5194, gap position 9 (zero-based j=8), is a genuine case where fragment assigns higher probability to lengthening than prefix or flat pace, with loss 1.850 versus 2.102 or 5.322. Key 5031, gap position 7, is a counterexample (near-steady, ordered 1.349 vs prefix 0.820 or flat 0.152). Key 4985 at gap position 5 loses to flat pace (1.151 vs 0.152). Source locators permit independently replaying these examples without redistributing input.

**Mechanism diagnostic, descriptive after scoring:** 2,452 of 6,865 training windows (35.72%) have a shortening ratio below 0.8; 121 (1.76%) lengthen by at least 1.25. Longer test targets have 18/779 (2.31%) shortening and 144/779 (18.49%) lengthening; 617/779 (79.20%) are nearly even. Of 495 nonfinal test gaps, 448 (90.51%) are nearly even and 30 (6.06%) lengthen. Of 284 final test gaps, 169 (59.51%) are nearly even and 114 (40.14%) lengthen. This is a strong distribution shift in recorded rhythm geometry, consistent with T-1374's caveat about long even codas and slower endings. It does not show why a whale produces them. The stationary fragment rule assumes a transfer across source length that the data do not support.

## Limits and next step

The model uses coarse gap-ratio classes, not discovered discrete phonemes. Adjacent ratios share an interval, the censoring of long calls by a 10-click maximum and the mix of coda types affect the distribution, the longer test set is small and drawn from the same collection, and temporal/prefix order is retrospective annotation with unknown actual receiver coverage. Model failure cannot exclude more complex hierarchical or nonlocal composition, acoustic/spectral features, or usage in conversations. We did not attempt to generate or interpret a whole new coda. No progress or discovery table change.

Next: access a distinct population with sufficient matched regular and uneven rhythm families, then freeze a leave-family/length-out fragment model that distinguishes local timing structure from trajectory or end position. Compare against rhythm-matched equal-pace and gap-order-preserving controls. Without that archive, more refits on these dates would not improve the evidence.
