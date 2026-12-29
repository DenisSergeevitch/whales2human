# T-4173 · Same-caller vs. cross-caller lag-1 closing-interval (ICI_last) persistence in S19A (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 4; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; reused `S19A`)
- **PR:** [#4173](https://github.com/DenisSergeevitch/whales2human/pull/4173) (follows up `T-4162`)
- **Frozen plan:** [`experiments/s19a-same-vs-cross-caller-ici-last-lag1/plan.md`](../../experiments/s19a-same-vs-cross-caller-ici-last-lag1/plan.md) (committed in `c55615801` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s19a-same-vs-cross-caller-ici-last-lag1/score.py) · [`check.py`](../../experiments/s19a-same-vs-cross-caller-ici-last-lag1/check.py) (`CHECK_PASS max_diff=5.551e-17`)
- **Dataset & earlier looks:** Reused `S19A` (`S19A.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`, one tag view per date across 14 calendar dates (normalized from 18 raw Date spellings) to avoid `T-3074` dual-tag duplicates). Earlier looks: T-1487, T-2524, T-3074, T-3388, T-4077, T-4078, T-4110–T-4114, T-4131–T-4135, T-4143–T-4147, T-4158–T-4162.

## Plain-language summary

Following up `T-4162`, does same-caller lag-1 Spearman persistence of closing interval (`ICI_last`) exceed cross-caller lag-1 persistence (`rho_same - rho_cross`) in one-view-per-date `S19A`? Across `14` qualifying calendar dates (`1984` items, after normalizing Hebrew month names `מרץ -> 03` and `מאי -> 05` before one-view-per-date selection), `P1` is **`0.3930`** (`12/14` positive, `p = 0.0020`, 95% CI `[0.1971, 0.6116]`). Guards: `G1` `0.3532` (`U=3`, `p=0.2474`), `G2` `0.3923` (`U=14`, `p=0.0015`), `G3` `0.3489` (`U=9`, `p=0.0099`), `G4` `0.3084` (`U=14`, `p=0.0298`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units (dates) | Pairs | `mean(rho_same - rho_cross)` | `p_val` | Pos dates | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (Non-overlapping consecutive pairs (`0 < gap <= 5.0 s`, same `REC` & `Bout`, `>= 6` same-caller & `>= 6` cross-caller pairs per date).) | 14 | 1984 | `0.3930` | `0.0020` | `12/14` | `[0.1971, 0.6116]` |
| **`G1`** (Tighter inter-coda window `0 < gap <= 2.0 s`.) | 3 | 383 | `0.3532` | `0.2474` | `3/3` | `[0.1359, 0.5275]` |
| **`G2`** (Exclude recording `sw061b00` (`T-2524`).) | 14 | 1450 | `0.3923` | `0.0015` | `12/14` | `[0.1918, 0.6064]` |
| **`G3`** (Restricted to focal tag wearer as second caller (`Focal_cur == 1`).) | 9 | 667 | `0.3489` | `0.0099` | `8/9` | `[0.1925, 0.4874]` |
| **`G4`** (Restricted to `nClicks >= 4` on both calls.) | 14 | 1925 | `0.3084` | `0.0298` | `11/14` | `[0.0718, 0.5527]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Misassigned local whale role numbers (`T-2524`), or bout-level coda-type uniformity shared equally by all callers in a bout.
- **Next decisive test:** Test closing-interval persistence across distinct callers on independent dual-tag deployments.



**Date normalization & correction history:** `S19A.csv` contains Hebrew month spellings (`מרץ` = `03`, `מאי` = `05`) that split `14` calendar dates into `18` raw `Date` strings (retaining `287` dual-tag links from `tools/coda-pairs.csv`, e.g., `sw090a`/`sw090b` on 31 March 2015). Both `score.py` and `check.py` now normalize `מרץ -> 03` and `מאי -> 05` (with an alias assertion) before selecting one tag view per calendar date, leaving `14` calendar dates and zero cross-tag duplicates. Original unnormalized run (preserved for transparency): raw Date labels (18 spellings).

**Closing-interval validation:** Both `score.py` and `check.py` require `len(icis) == nClicks - 1` so codas with truncated interval columns (e.g., `sw061b002_14375`, `54` clicks lacking `ICI53`) are excluded from pairs without bridging across them.



**Contiguous-interval sensitivity:** `ici_last` selects the last positive field when the count matches `nClicks - 1`, though internal holes can shift its index (e.g., `S19A` line 156 has 6 positive values through `ICI10` for 7 clicks). Requiring contiguous positive intervals before pairing without bridging leaves `1,978` pairs at `+0.3925` (same negative verdict).

## Reproduction

```bash
python3 -I experiments/s19a-same-vs-cross-caller-ici-last-lag1/score.py --self-test
python3 -I experiments/s19a-same-vs-cross-caller-ici-last-lag1/score.py --data-dir "$D" --json-out "$D/t4173.json"
python3 -I experiments/s19a-same-vs-cross-caller-ici-last-lag1/check.py --data-dir "$D" --score-json "$D/t4173.json"
```
