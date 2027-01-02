# T-4147 · Paired vs. unpaired-annotation coda tempo (mean ICI) in S19A (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 4; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; reused `S19A`)
- **PR:** [#4147](https://github.com/DenisSergeevitch/whales2human/pull/4147)
- **Frozen plan:** [`experiments/s19a-solo-vs-exchange-mean-ici/plan.md`](../../experiments/s19a-solo-vs-exchange-mean-ici/plan.md) (committed in `e89b27bbc` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s19a-solo-vs-exchange-mean-ici/score.py) · [`check.py`](../../experiments/s19a-solo-vs-exchange-mean-ici/check.py) (`CHECK_PASS max_diff=1.388e-17`)
- **Dataset & earlier looks:** Reused `S19A` (`S19A.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`, one tag view per date across 14 calendar dates (normalized from 18 raw Date spellings; 13 qualify for P1) to avoid `T-3074` dual-tag duplicates). Earlier looks: T-1487, T-2524, T-3074, T-3388, T-3549, T-3572, T-3597, T-3635, T-4077, T-4078, T-4110–T-4114, T-4131–T-4135.

## Plain-language summary

In one-view-per-date `S19A`, do codas inside labeled exchanges (`pair_category != ''`) differ systematically in mean click interval (`Duration / (nClicks - 1)`) from unpaired-annotation (`pair_category` blank) codas (`pair_category == ''`), measured by within-date `ln(median_meanICI_exchange / median_meanICI_unpaired)`? Across `13` qualifying calendar dates (`3028` items, after normalizing Hebrew month names `מרץ -> 03` and `מאי -> 05` before one-view-per-date selection), `P1` is **`-0.0092`** (`7/13` positive, `p = 0.9447`, 95% CI `[-0.2418, 0.2215]`). Guards: `G1` `-0.0343` (`U=13`, `p=0.7699`), `G2` `-0.0109` (`U=13`, `p=0.9359`), `G3` `-0.0338` (`U=12`, `p=0.7842`), `G4` `-0.0426` (`U=13`, `p=0.7020`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units (dates) | Codas | `mean_stat` | `p_val` | Pos dates | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All codas (`nClicks >= 3`, `Duration > 0`; `>= 3` paired & `>= 3` unpaired annotations per date).) | 13 | 3028 | `-0.0092` | `0.9447` | `7/13` | `[-0.2418, 0.2215]` |
| **`G1`** (Restricted to `nClicks >= 4`.) | 13 | 2980 | `-0.0343` | `0.7699` | `7/13` | `[-0.2544, 0.1816]` |
| **`G2`** (Exclude recording `sw061b00`.) | 13 | 2190 | `-0.0109` | `0.9359` | `7/13` | `[-0.2386, 0.2215]` |
| **`G3`** (Restricted to focal tag wearer (`Focal == 1`).) | 12 | 1143 | `-0.0338` | `0.7842` | `6/12` | `[-0.2499, 0.1476]` |
| **`G4`** (Fixed click count `nClicks == 5`.) | 13 | 2251 | `-0.0426` | `0.7020` | `6/13` | `[-0.2661, 0.1838]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Behavioral context or coda-type mixture differing between paired and unpaired annotations.
- **Next decisive test:** Compare paired vs. unpaired-annotation tempo strictly within identical coda types on independent deployments.



**Date normalization & correction history:** `S19A.csv` contains Hebrew month spellings (`מרץ` = `03`, `מאי` = `05`) that split `14` calendar dates into `18` raw `Date` strings (retaining `287` dual-tag links from `tools/coda-pairs.csv`, e.g., `sw090a`/`sw090b` on 31 March 2015). Both `score.py` and `check.py` now normalize `מרץ -> 03` and `מאי -> 05` (with an alias assertion) before selecting one tag view per calendar date, leaving `14` calendar dates and zero cross-tag duplicates. Original unnormalized run (preserved for transparency): raw Date labels (18 spellings).

**Labeling note:** A blank `pair_category` indicates only an unpaired annotation in `S19A.csv` (for example, the two blank rows at `14571.9758 s` and `14572.8078 s` in `sw061b00` have different whale labels).


**Annotation scope:** A blank `pair_category` in `S19A.csv` marks only an unpaired annotation and cannot establish solitary calling.

## Reproduction

```bash
python3 -I experiments/s19a-solo-vs-exchange-mean-ici/score.py --self-test
python3 -I experiments/s19a-solo-vs-exchange-mean-ici/score.py --data-dir "$D" --json-out "$D/t4147.json"
python3 -I experiments/s19a-solo-vs-exchange-mean-ici/check.py --data-dir "$D" --score-json "$D/t4147.json"
```
