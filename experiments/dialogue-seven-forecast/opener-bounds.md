# T-2937 follow-up II: how fragile is the apparent opener cue advantage?

2026-12-25 · @hey-dmitri with ChatGPT · [PR #2937](https://github.com/DenisSergeevitch/whales2human/pull/2937) · [Frozen audit plan](opener-bounds-plan.md), first commit `5a7d8106`; observed first bounds recorded and tipping test frozen in `772a8ebd` before tipping calculations. Parent [report](../../theories/current/dialogue-seven-forecast.md) and [selection audit](selection-audit.md).

**Decision: the sign of the descriptive opener gain survives every completion of the excluded outcomes, conditional on the original training and accepted evaluation labels. But two strategically changed retained labels suffice to erase it; no new acoustic evidence verifies those labels.** This is a conditional fixed-predictor evaluation audit, not new prediction or proof of communication. The original seven-endpoint decisions and their low detection/coverage remain unchanged.

## Scope and test

Original T-2937 opener model: 32 retained nonfocal opener cases on 11 dates; 5 next focal marks began within 5 s. Baseline dated-equal Brier .401601, plus anchor cue .232788 (42.04% reduction, but inadequate coverage and date bootstrap crosses zero). The [earlier selection audit](selection-audit.md) observed 45 opener opportunities eligible at anchor end, of which 8 valid-but-excluded outcomes and 5 with no future row were outside the original full-file screen. It established differential selection, not that selection explained the original gain.

All 45 anchors qualify using the original cutoff/prefix rules. Reconstructed X and Z for all 32 retained anchors identical to original features. For each candidate date, fit *only* original retained training cases on other dates, identical date weighting, standardization, penalty and clip/normalization. Verify retained date-level Brier losses differ at most 1.70e-15 from original replay. No fitting to excluded labels, change to features, cutoff or tuning. Use the same fixed predictions on all 45 anchor prefixes. No physical recipient identities, verified audibility or continuous annotation coverage. H=1/0 always denotes a marked rapid-focal-next-row contrast, not an observed biological response/silence. Five rows without a future mark remain unknown.

Source [S19A](../../SOURCES.md#s19a-retagged-deployment), Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant, field data DSWP, same pinned CSV and dates already used as all parent analyses. No new records. [T-258](../../theories/failed/opener-invites.md) previously found sparse openers; [T-131](../../theories/failed/matched-reply.md#coverage-post-hoc-after-review) examined missing-label bounds on a different comparison.

## Exact conditional identification intervals

Each uncertain evaluation outcome can be 0 or 1. Enumerate all possible completions; date weights fixed and normalized over the full candidate universe including uncertain rows. The following are exact finite-sample ranges (not confidence intervals or estimates of missing-label probabilities), conditional on the 32 accepted labels and on fixed model predictions. Absolute gain = baseline Brier − augmented Brier; relative = gain / baseline.

| Scenario | Cases / dates | Unknown outcomes | Assignments | Absolute gain range | Relative reduction range | Positive / assignments |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| All excluded outcomes flexible | 45 / 11 | 13 | 8,192 | +.06168 to +.26415 | +11.63% to +50.89% | 8,192/8,192 |
| Eight excluded annotations fixed, five unknown | 45 / 11 | 5 | 32 | +.08735 to +.10109 | +14.50% to +20.15% | 32/32 |
| All flexible, omit largest date 2015-03-02 | 31 / 10 | 9 | 512 | +.07050 to +.27383 | +12.91% to +51.75% | 512/512 |
| Excluded annotations fixed, omit largest date | 31 / 10 | 3 | 8 | +.09041 to +.10133 | +14.52% to +19.63% | 8/8 |

All completions clear the descriptive 2% gain threshold, none have undefined relative gain. The original 42% was measured only on retained cases; if the eight excluded marks are treated as correct, the full-set interval is 14.5–20.2%, not 42%. This is a smaller, different conditional comparison, not an improvement after refitting. No possible assignment of the 13 uncertain outcomes alone reverses gain while keeping the old accepted labels fixed; the selection audit therefore does not by itself account for the entire numerical advantage. Still no adequate original coverage, confidence interval or independent replication. There is no biological detection power implied by enumerating completions. Details including exact extrema assignments and dates, baseline and added loss ranges, and frozen probabilities in [opener-bounds.json](opener-bounds.json).

## Retained-label tipping diagnostic (post-bound, frozen separately)

The first bounds assume the 32 retained labels are correct. But a retained H0 does not prove absence of another unmarked call. For each threshold (nonpositive gain, and <=2% relative gain), choose the adversarial uncertain completion minimizing gain − threshold × baseline; rank possible adverse evaluation-only label changes. Aligned comparison: fixed models, no new training labels. This is *not* an estimate of annotation error rate.

| Assumption | Minimum H0→H1 changes to erase gain | Minimum H1→H0 | Minimum either direction | H0→H1 to reduce relative gain to <=2% |
| --- | ---: | ---: | ---: | ---: |
| All excluded flexible | 2/27 | 2/5 | 2/32 | 2 |
| Eight excluded marks fixed | 3/27 | 3/5 | 2/32 | 2 |
| Flexible, omit largest date | 2/18 | 2/4 | 2/22 | 2 |
| Eight excluded fixed where present, omit largest | 3/18 | 4/4 | 2/22 | 2 |

Primary counterexample: with worst completion of excluded cases, hypothetically relabel retained H0 anchors 2734 (2015-04-01) and 3557 (2014-04-29) to H1 (zero-based source CSV row locators). Fixed-predictor gain becomes −.01789, relative −3.72%. Zero or one such change cannot reverse it under this diagnostic. If 8 excluded marks are held fixed, the corresponding absolute threshold requires a third H0→H1 change (3556). Neither anchor is asserted to be misannotated. Other directions and threshold counterexamples, date omission and precise residual values in [opener-tipping.json](opener-tipping.json). One label also contributes to other date fits in original training, so if the biological annotations really were wrong, refitting could change the result in either direction. No claim about trained-model robustness to training-label errors.

## Reproduction and independent checks

See [replay README](README.md), Python 3.12 / NumPy 2.3.5, standard SQLite. Input CSV is the exact pinned S19A source external to project; no third-party rows published. From repo root:

```sh
export OPENBLAS_NUM_THREADS=1
E=experiments/dialogue-seven-forecast
python3 -I "$E/opener_bounds.py" "$INPUT_DIR/s19a.csv" > /tmp/opener-bounds.json
python3 -I "$E/opener_bounds_check.py" "$INPUT_DIR/s19a.csv" /tmp/opener-bounds.json
python3 -I "$E/opener_tipping.py" /tmp/opener-bounds.json > /tmp/opener-tipping.json
python3 -I "$E/opener_tipping_check.py" /tmp/opener-bounds.json /tmp/opener-tipping.json
```

- Independent SQL cutoff reconstruction matched all 45 anchor IDs (including record-end cases). Independent augmented weighted ridge on shared frozen features agreed with both forecast probabilities to max 3.342e-14. Analytic sum of per-case extrema matches absolute bounds; independent linear-fractional residual tests at reported relative extrema within 1.6e-15. Repeated primary output byte-identical, SHA-256 `13b06afac1325dea05606bed95e5e3f750571ffb19a2953aea31cbe7ecd96f4b`; check `19c61bc7ce863376d92dc83752c418964a0e0cc8b6d8a91ebe8306cffda0edfe`.
- Independent dynamic programming reproduces minimal tipping flip counts and residuals in all 24 threshold/scenario/direction comparisons. Repeated tipping output byte-identical, SHA-256 `b6da0ec108518ef72fbf249db42d1842d32c5ee30593ef981c6d4a6cd8d766db`; check `271e7b5b7a8fc8190fb8123ddb7449af76a959c97732c39431a4bdec7f1cc035`.

**Next decisive step:** audit the acoustic coverage and potential missed first marks on independent paired recordings, especially sparse high-leverage days, with verified direct paths and identities. Do not keep tuning thresholds on S19A. It cannot establish whether two retained negative labels are actually wrong. The original opening signal is worth a new well-covered test, but no discovery changed.
