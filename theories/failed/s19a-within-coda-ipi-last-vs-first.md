# T-4199 · Within-coda final vs. opening IPI ratio ln(IPI_last / IPI_first) in S19A (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 2; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; reused `S19A`)
- **PR:** [#4199](https://github.com/DenisSergeevitch/whales2human/pull/4199)
- **Frozen plan:** [`experiments/s19a-within-coda-ipi-last-vs-first/plan.md`](../../experiments/s19a-within-coda-ipi-last-vs-first/plan.md) (committed in `c05aece1c` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s19a-within-coda-ipi-last-vs-first/score.py) · [`check.py`](../../experiments/s19a-within-coda-ipi-last-vs-first/check.py) (`CHECK_PASS max_diff=8.674e-19`)
- **Dataset & earlier looks:** Reused `S19A` (`S19A.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`, one tag view per date across 14 calendar dates (normalized from 18 raw Date spellings) to avoid `T-3074` dual-tag duplicates; `65535` IPI filler excluded). Earlier looks: T-1487, T-2524, T-3074, T-3635, T-4077, T-4078, T-4114.

## Plain-language summary

In one-view-per-date `S19A`, for codas with `>= 3` valid IPIs in `[2.0, 9.0] ms` (excluding `65535` filler), does the last valid IPI differ systematically from the first valid IPI (`ln(IPI_last / IPI_first)`) across recording dates? Across `14` qualifying dates (`2937` items, after normalizing Hebrew month names `מרץ -> 03` and `מאי -> 05` before one-view-per-date selection), `P1` is **`-0.0015`** (`5/14` positive, `p = 0.5328`, 95% CI `[-0.0060, 0.0033]`). Guards: `G1` `0.0002` (`U=14`, `p=0.9654`), `G2` `-0.0021` (`U=14`, `p=0.4040`), `G3` `-0.0041` (`U=13`, `p=0.1200`), `G4` `-0.0010` (`U=14`, `p=0.7233`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units (dates) | Items | `mean_stat` | `p_val` | Pos dates | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All codas with `>= 3` valid IPIs in `[2.0, 9.0] ms` (`>= 6` codas/date).) | 14 | 2937 | `-0.0015` | `0.5328` | `5/14` | `[-0.0060, 0.0033]` |
| **`G1`** (Restricted to `nClicks == 5`.) | 14 | 2229 | `0.0002` | `0.9654` | `6/14` | `[-0.0046, 0.0061]` |
| **`G2`** (Exclude recording `sw061b00`.) | 14 | 2199 | `-0.0021` | `0.4040` | `4/14` | `[-0.0064, 0.0027]` |
| **`G3`** (Restricted to focal tag wearer (`Focal == 1`).) | 13 | 1135 | `-0.0041` | `0.1200` | `4/13` | `[-0.0101, 0.0002]` |
| **`G4`** (Require `>= 4` valid IPIs in `[2.0, 9.0] ms`.) | 14 | 2808 | `-0.0010` | `0.7233` | `5/14` | `[-0.0061, 0.0044]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Systematic head rotation during a coda shifting off-axis pulse-interval appearance, or reverberation buildup across consecutive clicks.
- **Next decisive test:** Test click-position IPI stability on calibrated on-axis DTAG recordings with head-orientation control.



**Date normalization & correction history:** `S19A.csv` contains Hebrew month spellings (`מרץ` = `03`, `מאי` = `05`) that split `14` calendar dates into `18` raw `Date` strings (retaining `287` dual-tag links from `tools/coda-pairs.csv`, e.g., `sw090a`/`sw090b` on 31 March 2015). Both `score.py` and `check.py` now normalize `מרץ -> 03` and `מאי -> 05` (with an alias assertion) before selecting one tag view per calendar date, leaving `14` calendar dates and zero cross-tag duplicates. Original unnormalized run (preserved for transparency): raw Date labels (18 spellings).

## Reproduction

```bash
python3 -I experiments/s19a-within-coda-ipi-last-vs-first/score.py --self-test
python3 -I experiments/s19a-within-coda-ipi-last-vs-first/score.py --data-dir "$D" --json-out "$D/t4199.json"
python3 -I experiments/s19a-within-coda-ipi-last-vs-first/check.py --data-dir "$D" --score-json "$D/t4199.json"
```
