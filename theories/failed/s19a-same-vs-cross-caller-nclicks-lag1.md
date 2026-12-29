# T-4169 · Same-caller vs. cross-caller lag-1 click-count persistence in S19A (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 4; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; reused `S19A`)
- **PR:** [#4169](https://github.com/DenisSergeevitch/whales2human/pull/4169) (follows up `T-4159`)
- **Frozen plan:** [`experiments/s19a-same-vs-cross-caller-nclicks-lag1/plan.md`](../../experiments/s19a-same-vs-cross-caller-nclicks-lag1/plan.md) (committed in `6bf4743d2` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s19a-same-vs-cross-caller-nclicks-lag1/score.py) · [`check.py`](../../experiments/s19a-same-vs-cross-caller-nclicks-lag1/check.py) (`CHECK_PASS max_diff=2.776e-17`)
- **Dataset & earlier looks:** Reused `S19A` (`S19A.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`, one tag view per date across 14 calendar dates (normalized from 18 raw Date spellings) to avoid `T-3074` dual-tag duplicates). Earlier looks: T-1487, T-2524, T-3074, T-3388, T-4077, T-4078, T-4110–T-4114, T-4131–T-4135, T-4143–T-4147, T-4158–T-4162.

## Plain-language summary

Following up `T-4159`, does same-caller lag-1 Spearman persistence of click count (`nClicks`) exceed cross-caller lag-1 persistence (`rho_same - rho_cross`) in one-view-per-date `S19A`? Across `12` qualifying calendar dates (`1881` items, after normalizing Hebrew month names `מרץ -> 03` and `מאי -> 05` before one-view-per-date selection), `P1` is **`0.6838`** (`12/12` positive, `p = 0.0007`, 95% CI `[0.5626, 0.8288]`). Guards: `G1` `0.1986` (`U=3`, `p=0.7545`), `G2` `0.6858` (`U=12`, `p=0.0008`), `G3` `0.7418` (`U=8`, `p=0.0083`), `G4` `0.6031` (`U=12`, `p=0.0010`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units (dates) | Pairs | `mean(rho_same - rho_cross)` | `p_val` | Pos dates | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (Non-overlapping consecutive pairs (`0 < gap <= 5.0 s`, same `REC` & `Bout`, `>= 6` same-caller & `>= 6` cross-caller pairs per date).) | 12 | 1881 | `0.6838` | `0.0007` | `12/12` | `[0.5626, 0.8288]` |
| **`G1`** (Tighter inter-coda window `0 < gap <= 2.0 s`.) | 3 | 386 | `0.1986` | `0.7545` | `2/3` | `[-0.7127, 0.8918]` |
| **`G2`** (Exclude recording `sw061b00` (`T-2524`).) | 12 | 1347 | `0.6858` | `0.0008` | `12/12` | `[0.5645, 0.8307]` |
| **`G3`** (Restricted to focal tag wearer as second caller (`Focal_cur == 1`).) | 8 | 646 | `0.7418` | `0.0083` | `8/8` | `[0.5965, 0.8900]` |
| **`G4`** (Restricted to `nClicks >= 4` on both calls.) | 12 | 1824 | `0.6031` | `0.0010` | `12/12` | `[0.4956, 0.7054]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Misassigned local whale role numbers (`T-2524`), or bout-level coda-type uniformity shared equally by all callers in a bout.
- **Next decisive test:** Test whether cross-caller click-count persistence exceeds bout-level coda-type frequencies on new deployments.



**Date normalization & correction history:** `S19A.csv` contains Hebrew month spellings (`מרץ` = `03`, `מאי` = `05`) that split `14` calendar dates into `18` raw `Date` strings (retaining `287` dual-tag links from `tools/coda-pairs.csv`, e.g., `sw090a`/`sw090b` on 31 March 2015). Both `score.py` and `check.py` now normalize `מרץ -> 03` and `מאי -> 05` (with an alias assertion) before selecting one tag view per calendar date, leaving `14` calendar dates and zero cross-tag duplicates. Original unnormalized run (preserved for transparency): raw Date labels (18 spellings).

**Power & rival note:** `G1` (within `2 s`) has only `3` qualifying dates (underpowered); per @sergey-nechaev's exploratory voice-shuffle check (`#4168`), click count retains an order-dependent residual (`+0.357`, `p = 0.003`) beyond within-exchange voice habit.

## Reproduction

```bash
python3 -I experiments/s19a-same-vs-cross-caller-nclicks-lag1/score.py --self-test
python3 -I experiments/s19a-same-vs-cross-caller-nclicks-lag1/score.py --data-dir "$D" --json-out "$D/t4169.json"
python3 -I experiments/s19a-same-vs-cross-caller-nclicks-lag1/check.py --data-dir "$D" --score-json "$D/t4169.json"
```
