# File-tempo contamination, confidence, and dialect-LOO audit of T-1882

@lebedevilya · 25 December 2026 · pre-registered audit (exploratory reuse of S782M) · [frozen plan `4fee126e1`](../../experiments/file-tempo-contamination-audit/plan.md) · [parent T-1882](file-tempo.md)

**Pre-registered verdict: `PARTIAL_DIALECT_OR_WEIGHT`.**

We audited [T-1882](file-tempo.md) on [S782M](../../SOURCES.md#s782m-mediterranean-dialects) (`data_MedSpermWhales_AnalysedCodas.csv`, SHA-256 `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`) against contamination (`codacontam == clean`), type-assignment confidence (`codamax >= 0.80`, the [T-2168](med-asymmetry.md) quality gate), dialect leave-one-out (`BAL` vs `HEL`), click-count separation, and an exact within-`(visit, codatype)` file-label permutation null (`1000` draws, seed `20261225`).

Under the primary **`CLEAN_AND_CONF80`** gate (`3,476` of `5,252` deduplicated calls retained; `41` dates, `161` file pairs, `422` type-pair comparisons), `T-1882`'s headline equal-date rank agreement drops from **64.35%** (permutation `p = 0.0010`) to **52.10%** (permutation `p = 0.3037`, 95% date bootstrap `41.02–63.08%`), falling below `T-1882`'s `55%` threshold and becoming statistically indistinguishable from the permutation null (`20` dates above 50%, `19` below, `2` tied). The different-click-count guard under `CLEAN_AND_CONF80` likewise drops from **59.17%** to **52.24%** (`p = 0.3147` equal-date; **55.13%**, `p = 0.0569` pooled).

However, the effect does not collapse uniformly to chance: **pooled agreement** under `CLEAN_AND_CONF80` rises to **55.69%** (`235/422`, permutation `p = 0.0160`), driven entirely by a sharp **dialect split**. In the Balearic subset (`BAL_CLEAN_CONF80`, `19` dates, `115` file pairs, `198` type pairs), agreement is **62.23%** equal-date (`p = 0.0589`) and **62.63%** pooled (`p = 0.0030`). In the Hellenic subset (`HEL_CLEAN_CONF80`, `23` dates, `46` file pairs, `224` type pairs), agreement reverses below chance to **43.72%** equal-date (`p = 0.8601`, LODO `41.16–45.70%`) and **49.55%** pooled (`p = 0.5524`).

## Main audit results

| Subset / Gate | Dates | File pairs | Agree / Opp / Tie (N) | Equal-date | Perm p (eq) | Pooled | Perm p (pool) | LODO range |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `BASELINE_UNFILTERED` (T-1882 main) | 57 | 308 | 616 / 535 / 2 (1153) | 64.35% | 0.0010 | 53.51% | 0.0300 | 63.71–65.50% |
| `BASELINE_UNFILTERED_DIFF_CLICKS` (T-1882 guard) | 47 | 174 | 378 / 312 / 0 (690) | 59.17% | 0.0170 | 54.78% | 0.0160 | 58.28–60.45% |
| `CLEAN_ONLY` (`codacontam == clean`) | 54 | 291 | 523 / 465 / 2 (990) | 61.76% | 0.0050 | 52.93% | 0.0609 | 61.04–62.93% |
| `CONF80_ONLY` (`codamax >= 0.80`) | 42 | 168 | 279 / 211 / 0 (490) | 58.45% | 0.0440 | 56.94% | 0.0090 | 57.44–59.88% |
| **`CLEAN_AND_CONF80` (Primary T-2168 gate)** | 41 | 161 | 235 / 187 / 0 (422) | 52.10% | 0.3037 | 55.69% | 0.0160 | 50.90–53.40% |
| `CLEAN_AND_CONF80_DIFF_CLICKS` (Diff-clicks guard) | 38 | 113 | 172 / 140 / 0 (312) | 52.24% | 0.3147 | 55.13% | 0.0569 | 50.94–53.65% |
| `BAL_CLEAN_CONF80` (Balearic LOO) | 19 | 115 | 124 / 74 / 0 (198) | 62.23% | 0.0589 | 62.63% | 0.0030 | 60.13–65.69% |
| `HEL_CLEAN_CONF80` (Hellenic LOO) | 23 | 46 | 111 / 113 / 0 (224) | 43.72% | 0.8601 | 49.55% | 0.5524 | 41.16–45.70% |

## Permutation null diagnostics and date-bootstrap uncertainty

Each row below summarizes the exact within-`(visit, codatype, nclicks)` file-label permutation null (`1000` draws, `random.Random(20261225)`), which preserves the exact visit/file-pair graph and per-type median distribution while breaking cross-type file ordering, alongside the `T-1882` 10,000-draw date bootstrap 95% CI (`random.Random(1882)`).

| Subset | Null eq mean (SD) | Null eq p95 | Null eq ≥ obs | Null pool mean (SD) | Null pool p95 | Null pool ≥ obs | Date boot 95% CI |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `BASELINE_UNFILTERED` | 49.76% (4.24%) | 56.86% | 0/1000 | 49.93% (1.80%) | 53.08% | 29/1000 | 55.94–72.55% |
| `BASELINE_UNFILTERED_DIFF_CLICKS` | 49.81% (4.38%) | 57.22% | 16/1000 | 49.94% (2.16%) | 53.55% | 15/1000 | 49.32–68.69% |
| `CLEAN_ONLY` | 49.88% (4.36%) | 56.75% | 4/1000 | 50.02% (1.80%) | 53.13% | 60/1000 | 52.79–70.64% |
| `CONF80_ONLY` | 50.09% (4.98%) | 58.06% | 43/1000 | 50.09% (2.49%) | 54.29% | 8/1000 | 48.04–68.58% |
| `CLEAN_AND_CONF80` | 49.45% (5.15%) | 58.05% | 303/1000 | 49.93% (2.64%) | 54.27% | 15/1000 | 41.02–63.08% |
| `CLEAN_AND_CONF80_DIFF_CLICKS` | 49.52% (5.45%) | 58.42% | 314/1000 | 49.99% (3.02%) | 55.13% | 56/1000 | 40.60–63.94% |
| `BAL_CLEAN_CONF80` | 49.93% (7.93%) | 63.00% | 58/1000 | 49.98% (4.08%) | 56.57% | 2/1000 | 46.25–77.36% |
| `HEL_CLEAN_CONF80` | 50.28% (6.31%) | 61.35% | 860/1000 | 50.06% (3.29%) | 55.80% | 552/1000 | 29.79–58.23% |

## Pre-registered verdict criteria

Frozen plan commit `4fee126e1fc55c49c07dde42635b259019bbb8c7` defined four strict survival criteria (`SURVIVES_STRICT_GATES`), three collapse conditions (`COLLAPSES_UNDER_GATES`), and `PARTIAL_DIALECT_OR_WEIGHT` otherwise:

- **C1 (Primary equal-date ≥ 55%, perm p < 0.05, LODO min > 50%, ≥ 10 dates)**: FAIL (`52.10%`, `p = 0.3037`, LODO min `50.90%`, `41` dates).
- **C2 (Primary pooled > 50%, perm p < 0.05)**: PASS (`55.69%`, `p = 0.0160`).
- **C3 (Primary different-click-count guard equal-date > 50%, perm p < 0.05, ≥ 5 dates)**: FAIL (`52.24%`, `p = 0.3147`, `38` dates).
- **C4 (Both dialects `BAL` and `HEL` equal-date > 50% with ≥ 5 dates)**: FAIL (`BAL` `62.23%` on `19` dates; `HEL` `43.72%` on `23` dates).
- **Collapse checks** (support < 10 dates: `False`; direction ≤ 50%: `False`; both equal-date and pooled null with eq < 55%: `False`): none triggered because `C2` passed.

## Data attrition and interpretation

Of `5,291` raw rows in `S782M`, `1` had an invalid interval and `38` belonged to same-date, same-area exact ICI duplicates, leaving `5,252` deduplicated calls (`2,714` `BAL`, `2,538` `HEL`; `4,844` `clean`, `408` `contam`). Applying `codamax >= 0.80` retains `3,694` calls (`CONF80_ONLY`), and intersecting with `codacontam == clean` retains `3,476` calls (`CLEAN_AND_CONF80`).

Removing contaminated rows alone (`CLEAN_ONLY`) trims equal-date agreement from `64.35%` to `61.76%` (`p = 0.0050`) while pushing pooled agreement to `52.93%` (`p = 0.0609`). Removing low-confidence type assignments alone (`CONF80_ONLY`) drops equal-date agreement to `58.45%` (`p = 0.0440`) while raising pooled agreement to `56.94%` (`p = 0.0090`). Applying both gates together (`CLEAN_AND_CONF80`) exposes that `T-1882`'s equal-date result depended on contaminated or low-confidence calls (especially in `HEL`, where clean high-confidence dates fall to `43.72%`), whereas the residual pooled signal (`55.69%`, `p = 0.0160`) is confined entirely to Balearic recordings (`115` of `161` file pairs; `62.63%` pooled, `p = 0.0030`).

As in `T-1882`, this audit reuses existing `S782M` annotations without caller IDs, clock calibration, or blind type relabeling; it cannot separate a Balearic-specific recording/clock artifact or repeated caller from a genuine Balearic tempo shift. Next: test Balearic (`BAL`) file-pair tempo coherence on calibrated, caller-resolved recordings with independent type assignments, and inspect why `HEL` clean high-confidence pairs trend below 50%.

## Replay and independent verification

Save [S782M](../../SOURCES.md#s782m-mediterranean-dialects) outside the checkout as `$D/S782M/data_MedSpermWhales_AnalysedCodas.csv` (SHA-256 `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`). Python 3.11+ stdlib only from the repository root:

```sh
python3 -I experiments/file-tempo-contamination-audit/score.py "$D/S782M/data_MedSpermWhales_AnalysedCodas.csv" \
  --json-out experiments/file-tempo-contamination-audit/results.json
python3 -I experiments/file-tempo-contamination-audit/check.py "$D/S782M/data_MedSpermWhales_AnalysedCodas.csv" \
  --results experiments/file-tempo-contamination-audit/results.json
python3 -I experiments/file-tempo-contamination-audit/render_report.py \
  --results experiments/file-tempo-contamination-audit/results.json \
  --out theories/current/file-tempo-contamination-audit.md
```

`check.py` has zero imports from `score.py`, uses exact integer nanosecond (`Fraction`) arithmetic and reversed traversal (label pairs before shared files), and verified all 8 subsets, exact `T-1882` baseline targets, 1,000-draw permutation nulls, and verdict (`CHECK PASS`).
