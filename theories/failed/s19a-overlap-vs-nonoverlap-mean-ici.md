# T-4145 · Overlapping vs. non-overlapping exchange coda tempo (mean ICI) in S19A (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 4; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; reused `S19A`)
- **PR:** [#4145](https://github.com/DenisSergeevitch/whales2human/pull/4145)
- **Frozen plan:** [`experiments/s19a-overlap-vs-nonoverlap-mean-ici/plan.md`](../../experiments/s19a-overlap-vs-nonoverlap-mean-ici/plan.md) (committed in `9bfc3334f` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s19a-overlap-vs-nonoverlap-mean-ici/score.py) · [`check.py`](../../experiments/s19a-overlap-vs-nonoverlap-mean-ici/check.py) (`CHECK_PASS max_diff=1.388e-17`)
- **Dataset & earlier looks:** Reused `S19A` (`S19A.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`, one tag view per date across 14 calendar dates (normalized from 18 raw Date spellings) to avoid `T-3074` dual-tag duplicates). Earlier looks: T-1487, T-2524, T-3074, T-3388, T-3549, T-3572, T-3597, T-3635, T-4077, T-4078, T-4110–T-4114, T-4131–T-4135.

## Plain-language summary

In one-view-per-date `S19A`, do codas in overlapping pairs differ systematically in mean inter-click interval (`Duration / (nClicks - 1)`) from codas in non-overlapping pairs (`ln(median_meanICI_overlap / median_meanICI_nonoverlap)`)? Across `12` qualifying calendar dates (`1291` items, after normalizing Hebrew month names `מרץ -> 03` and `מאי -> 05` before one-view-per-date selection), `P1` is **`0.1747`** (`8/12` positive, `p = 0.1539`, 95% CI `[-0.0026, 0.4376]`). Guards: `G1` `0.1410` (`U=12`, `p=0.1717`), `G2` `0.1742` (`U=12`, `p=0.1507`), `G3` `0.1168` (`U=10`, `p=0.9001`), `G4` `0.0335` (`U=11`, `p=0.0476`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units (dates) | Codas | `mean_stat` | `p_val` | Pos dates | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All paired codas (`nClicks >= 3`, `Duration > 0`; `>= 3` per group per date).) | 12 | 1291 | `0.1747` | `0.1539` | `8/12` | `[-0.0026, 0.4376]` |
| **`G1`** (Restricted to `nClicks >= 4`.) | 12 | 1266 | `0.1410` | `0.1717` | `8/12` | `[-0.0087, 0.3984]` |
| **`G2`** (Exclude recording `sw061b00`.) | 12 | 975 | `0.1742` | `0.1507` | `8/12` | `[-0.0029, 0.4478]` |
| **`G3`** (Restricted to focal tag wearer (`Focal == 1`).) | 10 | 622 | `0.1168` | `0.9001` | `4/10` | `[-0.0973, 0.4723]` |
| **`G4`** (Fixed click count `nClicks == 5`.) | 11 | 989 | `0.0335` | `0.0476` | `9/11` | `[0.0058, 0.0611]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Slower codas having longer duration (hence higher chance of overlap) or shared-click annotation artifacts (`T-2524`).
- **Next decisive test:** Compare tempo of overlapping vs. non-overlapping codas on independent dual-tag recordings with verified click attribution.



**Date normalization & correction history:** `S19A.csv` contains Hebrew month spellings (`מרץ` = `03`, `מאי` = `05`) that split `14` calendar dates into `18` raw `Date` strings (retaining `287` dual-tag links from `tools/coda-pairs.csv`, e.g., `sw090a`/`sw090b` on 31 March 2015). Both `score.py` and `check.py` now normalize `מרץ -> 03` and `מאי -> 05` (with an alias assertion) before selecting one tag view per calendar date, leaving `14` calendar dates and zero cross-tag duplicates. Original unnormalized run (preserved for transparency): raw Date labels (18 spellings).

## Reproduction

```bash
python3 -I experiments/s19a-overlap-vs-nonoverlap-mean-ici/score.py --self-test
python3 -I experiments/s19a-overlap-vs-nonoverlap-mean-ici/score.py --data-dir "$D" --json-out "$D/t4145.json"
python3 -I experiments/s19a-overlap-vs-nonoverlap-mean-ici/check.py --data-dir "$D" --score-json "$D/t4145.json"
```
