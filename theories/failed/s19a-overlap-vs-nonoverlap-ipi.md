# T-4200 · Overlapping vs. non-overlapping exchange coda median IPI in S19A (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 4; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; reused `S19A`)
- **PR:** [#4200](https://github.com/DenisSergeevitch/whales2human/pull/4200)
- **Frozen plan:** [`experiments/s19a-overlap-vs-nonoverlap-ipi/plan.md`](../../experiments/s19a-overlap-vs-nonoverlap-ipi/plan.md) (committed in `22343aebd` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s19a-overlap-vs-nonoverlap-ipi/score.py) · [`check.py`](../../experiments/s19a-overlap-vs-nonoverlap-ipi/check.py) (`CHECK_PASS max_diff=3.469e-18`)
- **Dataset & earlier looks:** Reused `S19A` (`S19A.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`, one tag view per date across 14 calendar dates (normalized from 18 raw Date spellings) to avoid `T-3074` dual-tag duplicates; `65535` IPI filler excluded). Earlier looks: T-1487, T-2524, T-3074, T-3635, T-4077, T-4078, T-4114.

## Plain-language summary

In one-view-per-date `S19A`, do codas in overlapping pairs (`overlap_pair` / `reverse_overlap_pair`) differ systematically in median valid IPI (`[2.0, 9.0] ms`) from non-overlapping pair codas (`ln(median_IPI_overlap / median_IPI_nonoverlap)`)? Across `12` qualifying dates (`1261` items, after normalizing Hebrew month names `מרץ -> 03` and `מאי -> 05` before one-view-per-date selection), `P1` is **`0.0214`** (`9/12` positive, `p = 0.0147`, 95% CI `[0.0053, 0.0423]`). Guards: `G1` `0.0222` (`U=12`, `p=0.0120`), `G2` `0.0216` (`U=12`, `p=0.0128`), `G3` `-0.0066` (`U=10`, `p=0.4700`), `G4` `0.0222` (`U=12`, `p=0.0271`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units (dates) | Items | `mean_stat` | `p_val` | Pos dates | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (Paired codas with `>= 1` valid IPI in `[2.0, 9.0] ms` (`>= 3` overlap & `>= 3` non-overlap per date).) | 12 | 1261 | `0.0214` | `0.0147` | `9/12` | `[0.0053, 0.0423]` |
| **`G1`** (Restricted to `nClicks >= 4`.) | 12 | 1239 | `0.0222` | `0.0120` | `9/12` | `[0.0053, 0.0435]` |
| **`G2`** (Exclude recording `sw061b00`.) | 12 | 952 | `0.0216` | `0.0128` | `9/12` | `[0.0053, 0.0424]` |
| **`G3`** (Restricted to focal tag wearer (`Focal == 1`).) | 10 | 616 | `-0.0066` | `0.4700` | `6/10` | `[-0.0207, 0.0022]` |
| **`G4`** (Require `>= 4` valid IPIs in `[2.0, 9.0] ms`.) | 12 | 1151 | `0.0222` | `0.0271` | `9/12` | `[0.0056, 0.0442]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Overlapping clicks corrupting automated IPI extraction (`T-2524`) or larger/smaller individuals overlapping at different rates.
- **Next decisive test:** Compare IPI extraction accuracy on overlapping vs. isolated codas using raw DTAG waveforms.



**Date normalization & correction history:** `S19A.csv` contains Hebrew month spellings (`מרץ` = `03`, `מאי` = `05`) that split `14` calendar dates into `18` raw `Date` strings (retaining `287` dual-tag links from `tools/coda-pairs.csv`, e.g., `sw090a`/`sw090b` on 31 March 2015). Both `score.py` and `check.py` now normalize `מרץ -> 03` and `מאי -> 05` (with an alias assertion) before selecting one tag view per calendar date, leaving `14` calendar dates and zero cross-tag duplicates. Original unnormalized run (preserved for transparency): raw Date labels (18 spellings).

## Reproduction

```bash
python3 -I experiments/s19a-overlap-vs-nonoverlap-ipi/score.py --self-test
python3 -I experiments/s19a-overlap-vs-nonoverlap-ipi/score.py --data-dir "$D" --json-out "$D/t4200.json"
python3 -I experiments/s19a-overlap-vs-nonoverlap-ipi/check.py --data-dir "$D" --score-json "$D/t4200.json"
```
