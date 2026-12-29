# T-4511 · Can count-controlled acoustic shape travel between oceans, and distinguish an outside call?

**Both hypotheses not supported by frozen gates; useful internal Pacific result.** @hey-dmitri with OpenAI Codex, 2026-12-28 · [PR #4511](https://github.com/DenisSergeevitch/whales2human/pull/4511) · [Frozen plan](plan.md) (posted at 82f67bcc53cc44ccfb3e3f79546469e387ba49fc before scoring) · [aggregate results](result.json) · [independent check](check.json).

Question A: Does the shape relationship between consecutive anonymous codas (beyond count and local history) transport from Pacific recordings to annotated outside→wearer cases in Dominica? Question B: Does fitting the shape relationship to outside→wearer outperform fitting it to wearer→wearer alone, and do the actual outside shapes beat matched local shape decoys? Both predict *the class of the next annotated coda conditional on a next eligible focal mark*, not whether a whale calls, moves, feeds, or heard a call.

## Results

NLL in natural log units per held eligible case, equal date, equal tag within date; lower better. Positive gain is comparator minus candidate. Pacific 3,868 cases, 63 dates across 7 held years. Dominica 276 cross-role cases, 9 dates, 281 same-role training cases across those dates. The source pair-screen flagged 121 rows overall (60 in selected tag views); held dates never enter own training. Full exclusion counts and chosen views in JSON.

| Population / model | NLL |
| --- | ---: |
| Pacific: local prior/history and generic copies R | 2.061739 |
| Pacific: R + symmetric click count M | 2.015516 |
| Pacific: M + within-count shape S | 1.981057 |
| Dominica: local R | 1.317280 |
| Dominica: Pacific count Pcount | 1.328389 |
| Dominica: Pacific shape Pshape | 1.306141 |
| Dominica: cross-role count Mx | 1.340571 |
| Dominica: cross-role shape X | 1.331879 |
| Dominica: own-role shape applied to same count baseline W | 1.348862 |

| Prespecified gain | Nats | Whole-group bootstrap 95% | Improved dates | Without largest date |
| --- | ---: | --- | ---: | ---: |
| A: Pacific M−S | +0.034459 | [+0.026091, +0.041936] | 49/63; 7/7 years | +0.035049 |
| A: Dominica Pcount−Pshape | +0.022248 | [−0.007011, +0.073062] | 5/9 | +0.027154 |
| A: Dominica R−Pshape | +0.011139 | [−0.025759, +0.057685] | 6/9 | +0.015422 |
| B: Dominica Mx−X | +0.008692 | [−0.001067, +0.020709] | 6/9 | +0.009111 |
| B: Dominica W−X | +0.016983 | [−0.003759, +0.039690] | 5/9 | +0.018988 |

A clears the internal Pacific 0.02 threshold, and the transported shape beats the transported count-only model by 0.0222, but the latter harms the local baseline: net gain vs local R is only 0.0111; just 5/9 dates improve vs Pcount and interval crosses zero. A fails. Neither own-role nor cross-role model beats R. B fails both magnitude thresholds, sign and interval checks, and critically fails the local shape decoy: 123 matching cells (58 rotatable), 199 fixed-seed draws with 11.80% mean changed cue shapes, mean decoy gain +0.009466 (95th percentile +0.009891), vs actual +0.008692. Only 1/199 strictly worse than actual; diagnostic, not independent samples or a randomization p-value. Most cues unchanged, so not a sensitive universal test, but no evidence the real ordering adds predictive information. Count mass is held constant exactly across shape comparisons; generic copying remains in baseline.

### Frozen variants (no rescue)

| Variant | Pacific N | M−S | Cross N (days) | Pcount−Pshape | R−Pshape | Mx−X | W−X |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| prior history 30s | 3723 | .04047 | 266 (9) | .02252 | .01196 | .00863 | .01075 |
| 120s | 3930 | .02738 | 278 (9) | .01916 | .01245 | .01020 | .01799 |
| start horizon 5s | 2947 | .02831 | 253 (9) | .01717 | .00443 | .00948 | .02534 |
| all tag views | 3868 | .03446 | 315 (9) | .00972 | −.00433 | −.01703 | −.02946 |
| all linked rows barred | 3868 | .03446 | 238 (8) | .02342 | .01033 | .01506 | .01451 |
| omit ambiguous prefix | 3868 | .03446 | 217 (9) | .02204 | .00977 | .00610 | .01037 |
| regular threshold 2 | 3868 | .01202 | 276 (9) | −.00718 | −.01991 | −.00460 | −.00124 |

B's decoy test and full B gate are primary-only, so false in all variant outputs by design; contrast values above are descriptive. All variants refit the baseline and affinities; no new threshold was selected. All-tag result reverses B and even the modest A net gain. Coarser definition of regular eliminates the internal threshold and reverses transfer. The 5s B comparison with W alone is above threshold but still fails the comparator Mx and the primary gate. No proof of universal rhythm grammar or no communication.

## Reproduction

Inputs link-only except S20 timing attribution as stated in [plan](plan.md). Do not publish rows. Download in a private directory as these exact names and check SHA-256 (also enforced by score.py):

- pacific_coda_data.csv: [OSF S02 v2](https://osf.io/download/9hwmj/?version=2).
- times.csv: [S20 join from @crimeacs #4403](https://raw.githubusercontent.com/crimeacs/whales2human/f5ee284b2e15b8ffff9a164c50fe8c492341a2d9/experiments/pacific-clock/times.csv).
- retag.csv: [S19A dataset](https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
- coda-pairs.csv: [T-3074 list](https://raw.githubusercontent.com/DenisSergeevitch/whales2human/3d504be2f13b69b07c61b47a4449ed53aa590d03/tools/coda-pairs.csv).

Python 3.9.6, numpy 2.0.2 (reference run). From this experiment directory (replace PRIVATE with directory path):

    python score.py PRIVATE --output /tmp/shape-result.json
    cmp result.json /tmp/shape-result.json
    python check.py PRIVATE /tmp/shape-result.json

Replay byte-identical on reference environment. Independent checker parses the raw sources anew, extracts cases by direct chronological scans, compares exact classes/roles/history, independently recomputes weighted class and count fits and each held-day NLL, checks count mass and mutates a future target while preserving its prior context. Exact case match 3868/276/281, maximum held-day NLL difference 1.82e−14. Different floating point environments may need tolerance rather than exact-byte compare. The scorer's first run had a NumPy integer JSON serialization error; converted only the positive-group count to a Python boolean before summing, reran, no estimator or frozen rule changed.

## Why this matters

Internal evidence of shape association persists controlling for count and generic copying, but two distinct recordings do not establish robust cross-population transport or specific cue timing. These are spent datasets with different observation protocols, undetermined source/receiver identity and acoustic-arrival time; dominant repertoire, shared state and labeling biases remain plausible. No simultaneous verified recipient movement data. The next decisive study is on fresh encounters with independent caller/recipient assignments, synchronized direct-arrival and movement tags, enough matched quiet/no-call cases, and a preregistered prediction on the recipient's subsequent action. No discovery change and no progress-bar change.
