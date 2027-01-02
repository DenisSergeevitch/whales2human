# T-4146 · Paired vs. unpaired-annotation coda duration in S19A (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 4; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; reused `S19A`)
- **PR:** [#4146](https://github.com/DenisSergeevitch/whales2human/pull/4146)
- **Frozen plan:** [`experiments/s19a-solo-vs-exchange-coda-duration/plan.md`](../../experiments/s19a-solo-vs-exchange-coda-duration/plan.md) (committed in `9e2771078` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s19a-solo-vs-exchange-coda-duration/score.py) · [`check.py`](../../experiments/s19a-solo-vs-exchange-coda-duration/check.py) (`CHECK_PASS max_diff=1.388e-17`)
- **Dataset & earlier looks:** Reused `S19A` (`S19A.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`, one tag view per date across 14 calendar dates (normalized from 18 raw Date spellings) to avoid `T-3074` dual-tag duplicates). Earlier looks: T-1487, T-2524, T-3074, T-3388, T-3549, T-3572, T-3597, T-3635, T-4077, T-4078, T-4110–T-4114, T-4131–T-4135.

## Plain-language summary

In one-view-per-date `S19A`, do codas inside labeled exchanges (`pair_category != ''`) differ systematically in duration from unlabeled unlabelled (`pair_category` blank) codas (`pair_category == ''`), measured by within-date `ln(median_dur_exchange / median_dur_unpaired)`? Across `13` qualifying calendar dates (`3028` items, after normalizing Hebrew month names `מרץ -> 03` and `מאי -> 05` before one-view-per-date selection), `P1` is **`-0.0855`** (`6/13` positive, `p = 0.3872`, 95% CI `[-0.2579, 0.0739]`). Guards: `G1` `-0.0811` (`U=13`, `p=0.4040`), `G2` `-0.0849` (`U=13`, `p=0.3919`), `G3` `-0.0524` (`U=12`, `p=0.6570`), `G4` `-0.0426` (`U=13`, `p=0.7051`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units (dates) | Codas | `mean_stat` | `p_val` | Pos dates | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All codas (`nClicks >= 3`, `Duration > 0`; `>= 3` paired & `>= 3` unpaired annotations per date).) | 13 | 3028 | `-0.0855` | `0.3872` | `6/13` | `[-0.2579, 0.0739]` |
| **`G1`** (Restricted to `nClicks >= 4`.) | 13 | 2980 | `-0.0811` | `0.4040` | `6/13` | `[-0.2625, 0.0777]` |
| **`G2`** (Exclude recording `sw061b00`.) | 13 | 2190 | `-0.0849` | `0.3919` | `6/13` | `[-0.2621, 0.0685]` |
| **`G3`** (Restricted to focal tag wearer (`Focal == 1`).) | 12 | 1143 | `-0.0524` | `0.6570` | `5/12` | `[-0.2534, 0.1291]` |
| **`G4`** (Fixed click count `nClicks == 5`.) | 13 | 2251 | `-0.0426` | `0.7051` | `6/13` | `[-0.2732, 0.1770]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Behavioral context or coda-type mixture differing between paired and unpaired annotations.
- **Next decisive test:** Compare paired vs. unpaired-annotation coda duration strictly within identical coda types on independent deployments.



**Date normalization & correction history:** `S19A.csv` contains Hebrew month spellings (`מרץ` = `03`, `מאי` = `05`) that split `14` calendar dates into `18` raw `Date` strings (retaining `287` dual-tag links from `tools/coda-pairs.csv`, e.g., `sw090a`/`sw090b` on 31 March 2015). Both `score.py` and `check.py` now normalize `מרץ -> 03` and `מאי -> 05` (with an alias assertion) before selecting one tag view per calendar date, leaving `14` calendar dates and zero cross-tag duplicates. Original unnormalized run (preserved for transparency): raw Date labels (18 spellings).

**Annotation scope:** A blank `pair_category` in `S19A.csv` marks only an unpaired annotation and cannot establish solitary calling (for example, in `sw061b001_124`, role 2 has a blank `pair_category` at `149.4538 s`, just `58.2 ms` after role 1 starts).

## Reproduction

```bash
python3 -I experiments/s19a-solo-vs-exchange-coda-duration/score.py --self-test
python3 -I experiments/s19a-solo-vs-exchange-coda-duration/score.py --data-dir "$D" --json-out "$D/t4146.json"
python3 -I experiments/s19a-solo-vs-exchange-coda-duration/check.py --data-dir "$D" --score-json "$D/t4146.json"
```
