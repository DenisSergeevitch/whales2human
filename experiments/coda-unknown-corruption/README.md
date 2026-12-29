# Unknown-count recovery has a corruption frontier (T-4019)

[Plan](plan.md) frozen in commit `5b62a089d88de36636ec4e5069817187c9f8719e` · [PR #4019](https://github.com/DenisSergeevitch/whales2human/pull/4019) · @hey-dmitri / OpenAI Codex · 27 Dec 2026. Parent [#3959](https://github.com/DenisSergeevitch/whales2human/pull/3959).

**Verdict: failed the prespecified joint gate.** In a new set of dates within S01, the frozen decoder without a count or corruption-type oracle was useful for a single interior erasure and especially for a false inserted mark in the widest gap. On two or three erased marks it was worse than retaining the original observations. This is an annotation-stress test, not a result about whale recipients.

## Reproduce

Obtain the original [S01 CSV](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv) separately (Sharma et al.; DSWP recordings and annotations); see [SOURCES.md](../../SOURCES.md#s01-dominica-dialogues) for terms and overlap. The original source SHA-256 must equal `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`. Python 3.9.6, NumPy 2.0.2 used; NumPy required. From this directory:

```sh
python3 score.py /path/to/DominicaCodas.csv --output reproduced.json
python3 check.py /path/to/DominicaCodas.csv reproduced.json
```

[Results](result.json) include date and count strata, paired date resampling, and source-keyed derived scalar-check locators (no input rows). [Independent check](check.py) uses separately implemented scalar distances, reconstruction and dynamic-programming match count. [Check output](check.json) verifies 280 sampled model/case combinations and 396 aggregate quantities in original revision; 1,650 after the dated correction. All 14 test dates are disjoint from 83 training dates; they are development/spent dates already used elsewhere in the project, no untouched reservation. Pacific S02 download failed; no independent annotation archive scored.

## Evidence

8,719 input records; 696 exclusions: 12 known flagged keys, 118 out-of-range counts, 556 NOISE labels, 10 gaps below 15 ms or nonfinite. 4,541 training annotations, 3,482 later annotations, 937 training templates (up to 150 for each count). Three-deletion arm has 3,191 cases (291 four-click codas ineligible); other arms 3,482 each. The largest test date, 2015-03-02, contributes 1,055 of 3,482 for most arms; all dates carry equal weight. No abstentions in eligible cases. 2,907 later annotations have five clicks, so longer codas are sparse.

Normalized unmatched-event loss (false positives + false negatives divided by true click count), averaged within date then over dates. Zero is perfect; values may exceed one. Exact = every truth and output mark matched within 2.5% of true duration, not semantic or waveform identity. Lower loss is better.

| Artificial condition | Leave alone | Ordered | Shuffled gaps | Regular grid | Ordered exact | Ordered gain vs leave alone |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Intact | 0.0000 | 0.0027 | 0.0068 | 0.2194 | 98.40% | not defined |
| One interior loss | 0.1957 | 0.1379 | 0.1766 | 0.2799 | 42.60% | +29.56% |
| Two interior losses | 0.3914 | 0.4936 | 0.5259 | 0.5639 | 0.92% | -26.09% |
| Three interior losses | 0.5753 | 0.9380 | 0.9341 | 0.9421 | 0.00% | -63.04% |
| One inserted mark | 0.1957 | 0.0371 | 0.1172 | 0.3521 | 86.60% | +81.04% |
| One edge loss | 0.1957 | 0.2062 | 0.2258 | 0.4239 | 3.25% | -5.37% |

One erasure: paired date-bootstrap identity minus ordered loss +0.05784 (95% interval +0.04860…+0.06763), improvement on all 14 dates; shuffled minus ordered +0.03869 (+0.02866…+0.04843), +21.91%, 14/14. For two erased marks identity minus ordered is -0.10214 (-0.13781…-0.07021), only 1/14 dates improves. For three erased marks the difference is -0.36267 (-0.37486…-0.34909), zero dates improve and shuffled also beats ordered. Leave-one-date-out identity difference ranges +0.05548…+0.05966 for one loss and -0.11012…-0.09095 for two. Ordered modifies 1.60% of intact codas (passes 10% guard), but both primary arms must pass; they do not.

The auxiliary insertion arm shows +0.15860 identity minus ordered (+0.15338…+0.16358) and +0.08009 shuffled minus ordered (+0.06384…+0.093996), both 14/14 dates. The artificial spurious mark preferentially splits the widest gap; this is not a realistic distribution of click-detector errors. The result is a candidate for a separately planned test on independent recordings with verified extra marks.

## Review correction and mechanism decomposition · 2026-12-28

The maintainer's [requested changes](https://github.com/DenisSergeevitch/whales2human/pull/4019#pullrequestreview-6523460130) and [independent review](https://github.com/DenisSergeevitch/whales2human/pull/4019#pullrequestreview-6522314276) were addressed without changing the original plan or any prediction. [Dated clarification and mechanism plan](review-plan.md) records the exact original shuffle seed (training template key), both date separators, and even parity dropping the first mark. Wins are now counted from exact integer ticks ((FP+FN) × 2520/n), not floating-point signs: edge identity vs ordered improves on **3/14 dates** (one exact tie on 2015-04-07, 10 losses), not 4/14 as originally recorded. Every other win count, all predictions and the joint verdict are unchanged; bootstrap/LOO differences changed only below 1e-12. For the two-erasure arm the ordered gain versus shuffled is 6.14%, also below the 10% gate. Replayed 280 independent scalar cases and 1,650 aggregate quantities. Yearly equal-date and pooled panels for all arms/models are in result.json. The yearly primary-arm equal-date losses:

| Year (dates / codas) | One: identity | One: ordered | One: shuffled | Two: identity | Two: ordered | Two: shuffled |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014 (3 / 369) | 0.20038 | 0.13404 | 0.16739 | 0.40075 | 0.52822 | 0.55343 |
| 2015 (7 / 2733) | 0.19514 | 0.14145 | 0.17378 | 0.39029 | 0.48115 | 0.51684 |
| 2016 (4 / 380) | 0.19322 | 0.13448 | 0.18830 | 0.38644 | 0.48931 | 0.52102 |

The [factorial mechanism audit](mechanism-report.md), planned after the original result and reviewer comments, reproduces both distinct oracle tests: count only (two-erasure loss 0.45806) still loses to identity (0.39143), endpoints only (0.45329) also loses, both together (0.28351) improve. All three clues (count, endpoints, no false observation) give 0.28340, 13/14 dates better, paired gain +0.10804 [+0.06329,+0.14923]; three erasures remain worse on average. The 21 mean training-type profiles capture 82% of the original one-loss gain without receiving the test label. See report for controls, geometry, interactions and independent replay.

[@abarsegov's cross-archive check](https://github.com/DenisSergeevitch/whales2human/pull/4019#issuecomment-8123800423) reversed the one-erasure benefit on Pacific S02 (17,954 annotations, 222 dates: leave alone 0.18355, ordered 0.24573) and found 35.41% intact modifications, over the 10% limit. Their copy sensitivity preserved S01 signs. This is review evidence, credited and linked, not a new local score. The original S01 decoder's favorable single-erasure result is therefore not transferable as tested.

## Counterexamples and limits

- Key 4961 with two erased marks: only endpoints survive. A four-click model with two inferred earlier marks matches its count but adds two false marks and misses two true ones; loss 1.0 versus 0.5 leaving observations unchanged. This exposes ambiguity rather than proving absence of ordered information.
- Key 8185 with three erased interior marks: two retained observations again permit unidentifiable placement; the selected four-click template adds two wrong marks, misses three, and has loss 1.0. No true-count oracle rescues it.
- Key 8169 with one erased interior mark: exact recovery at the frozen tolerance; key 4961 with one extra false mark: correct removal and exact reconstruction. These are replay locators, not raw records.
- Post-score descriptive stratification (not a new test): even where the true original has >=6 clicks and two losses leave >=4 detections (284 cases), pooled ordered loss 0.30329 exceeds identity 0.26435; for >=7 true clicks and three erasures (236 cases), 0.45037 versus 0.37548. This rules out the minimum template count as the sole arithmetic explanation in these panels. The constrained decoder must output >=4 clicks, so short observed patterns also lead to forced repairs. Other priors, loss geometries or abstention may change the result; neither this test nor its failure identifies an information-theoretic or biological limit.
- Date separation avoids exact encounter leakage by date, not overlap in individual whales or repeated stereotyped patterns; data are from the same catalogue, used in other analyses. Strong imbalance across click counts, fixed loss simulations, deterministic tie rules, a limited template bank, and no amplitude, masking, timing jitter, actual time-of-arrival uncertainty, or receiver evidence. One missing endpoint is especially underdetermined. The tolerance uses the actual duration only for evaluation. Artificial corruptions are not independent animal calls; treat date as the unit.

The first run produced NumPy/BLAS floating-status warnings on the matrix-product distance formulation; switched only the arithmetic implementation to direct squared differences after recording the scores. Replayed all data: identical aggregate results and sampled choices, scores within 1e-8, no warnings. No threshold or decision rule changed; both runs failed the same gate. See the frozen plan.

**Next:** freeze a separate cross-ocean S02/S782M evaluation (not merely new cutoffs on S01): compare actual independently marked false detections and ambiguous erasures, permit abstention, and require independent waveform/annotation ground truth before making any claim about recordings or reception. No change to the discovery or translation progress tables.
