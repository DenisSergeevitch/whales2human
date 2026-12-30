# T-4197 · Within-date median IPI (body-size proxy) vs. coda duration in S19A (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 2; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; reused `S19A`)
- **PR:** [#4197](https://github.com/DenisSergeevitch/whales2human/pull/4197)
- **Frozen plan:** [`experiments/s19a-ipi-vs-coda-duration/plan.md`](../../experiments/s19a-ipi-vs-coda-duration/plan.md) (committed in `8f38b3be8` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s19a-ipi-vs-coda-duration/score.py) · [`check.py`](../../experiments/s19a-ipi-vs-coda-duration/check.py) (`CHECK_PASS max_diff=2.776e-17`)
- **Dataset & earlier looks:** Reused `S19A` (`S19A.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`, one tag view per date across 14 calendar dates (normalized from 18 raw Date spellings) to avoid `T-3074` dual-tag duplicates; `65535` IPI filler excluded). Earlier looks: T-1487, T-2524, T-3074, T-3635, T-4077, T-4078, T-4114.

## Plain-language summary

In one-view-per-date `S19A`, does a coda's median valid IPI (`[2.0, 9.0] ms`, excluding `65535` filler) predict its total duration (`Duration`) within each recording date? Across `14` qualifying dates (`3070` items, after normalizing Hebrew month names `מרץ -> 03` and `מאי -> 05` before one-view-per-date selection), `P1` is **`0.0267`** (`7/14` positive, `p = 0.6896`, 95% CI `[-0.0982, 0.1511]`). Guards: `G1` `0.0850` (`U=14`, `p=0.1927`), `G2` `0.0176` (`U=14`, `p=0.7894`), `G3` `0.1164` (`U=13`, `p=0.1665`), `G4` `0.0716` (`U=14`, `p=0.3061`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units (dates) | Items | `mean_stat` | `p_val` | Pos dates | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All codas with `>= 1` valid IPI in `[2.0, 9.0] ms` and `Duration > 0` (`>= 6` codas/date).) | 14 | 3070 | `0.0267` | `0.6896` | `7/14` | `[-0.0982, 0.1511]` |
| **`G1`** (Restricted to `nClicks == 5` (fixed click count).) | 14 | 2305 | `0.0850` | `0.1927` | `9/14` | `[-0.0349, 0.1979]` |
| **`G2`** (Exclude recording `sw061b00`.) | 14 | 2269 | `0.0176` | `0.7894` | `7/14` | `[-0.1037, 0.1382]` |
| **`G3`** (Restricted to focal tag wearer (`Focal == 1`).) | 13 | 1141 | `0.1164` | `0.1665` | `9/13` | `[-0.0312, 0.2614]` |
| **`G4`** (Require `>= 4` valid IPIs in `[2.0, 9.0] ms`.) | 14 | 2808 | `0.0716` | `0.3061` | `9/14` | `[-0.0647, 0.1956]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Individual callers of different sizes preferring different coda types on the same date.
- **Next decisive test:** Test body-size (IPI) vs. coda duration across known individuals producing the same coda type on independent deployments.



**Date normalization & correction history:** `S19A.csv` contains Hebrew month spellings (`מרץ` = `03`, `מאי` = `05`) that split `14` calendar dates into `18` raw `Date` strings (retaining `287` dual-tag links from `tools/coda-pairs.csv`, e.g., `sw090a`/`sw090b` on 31 March 2015). Both `score.py` and `check.py` now normalize `מרץ -> 03` and `מאי -> 05` (with an alias assertion) before selecting one tag view per calendar date, leaving `14` calendar dates and zero cross-tag duplicates. Original unnormalized run (preserved for transparency): raw Date labels (18 spellings).

## Reproduction

```bash
python3 -I experiments/s19a-ipi-vs-coda-duration/score.py --self-test
python3 -I experiments/s19a-ipi-vs-coda-duration/score.py --data-dir "$D" --json-out "$D/t4197.json"
python3 -I experiments/s19a-ipi-vs-coda-duration/check.py --data-dir "$D" --score-json "$D/t4197.json"
```
