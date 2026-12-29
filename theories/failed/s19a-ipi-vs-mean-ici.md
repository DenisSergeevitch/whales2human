# T-4198 · Within-date median IPI (body-size proxy) vs. coda tempo (mean ICI) in S19A (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 2; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; reused `S19A`)
- **PR:** [#4198](https://github.com/DenisSergeevitch/whales2human/pull/4198)
- **Frozen plan:** [`experiments/s19a-ipi-vs-mean-ici/plan.md`](../../experiments/s19a-ipi-vs-mean-ici/plan.md) (committed in `caf1a1f63` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s19a-ipi-vs-mean-ici/score.py) · [`check.py`](../../experiments/s19a-ipi-vs-mean-ici/check.py) (`CHECK_PASS max_diff=1.388e-17`)
- **Dataset & earlier looks:** Reused `S19A` (`S19A.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`, one tag view per date across 14 calendar dates (normalized from 18 raw Date spellings) to avoid `T-3074` dual-tag duplicates; `65535` IPI filler excluded). Earlier looks: T-1487, T-2524, T-3074, T-3635, T-4077, T-4078, T-4114.

## Plain-language summary

In one-view-per-date `S19A`, does a coda's median valid IPI (`[2.0, 9.0] ms`) predict its mean click interval (`Duration / (nClicks - 1)`) within each recording date? Across `14` qualifying dates (`3070` items, after normalizing Hebrew month names `מרץ -> 03` and `מאי -> 05` before one-view-per-date selection), `P1` is **`0.0214`** (`8/14` positive, `p = 0.6859`, 95% CI `[-0.0821, 0.1200]`). Guards: `G1` `0.0850` (`U=14`, `p=0.1919`), `G2` `0.0143` (`U=14`, `p=0.7780`), `G3` `0.0408` (`U=13`, `p=0.6325`), `G4` `0.0204` (`U=14`, `p=0.7036`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units (dates) | Items | `mean_stat` | `p_val` | Pos dates | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All codas with `>= 1` valid IPI in `[2.0, 9.0] ms` and `nClicks >= 3` (`>= 6` codas/date).) | 14 | 3070 | `0.0214` | `0.6859` | `8/14` | `[-0.0821, 0.1200]` |
| **`G1`** (Restricted to `nClicks == 5`.) | 14 | 2305 | `0.0850` | `0.1919` | `9/14` | `[-0.0332, 0.2005]` |
| **`G2`** (Exclude recording `sw061b00`.) | 14 | 2269 | `0.0143` | `0.7780` | `8/14` | `[-0.0841, 0.1071]` |
| **`G3`** (Restricted to focal tag wearer (`Focal == 1`).) | 13 | 1141 | `0.0408` | `0.6325` | `7/13` | `[-0.1112, 0.1912]` |
| **`G4`** (Require `>= 4` valid IPIs in `[2.0, 9.0] ms`.) | 14 | 2808 | `0.0204` | `0.7036` | `7/14` | `[-0.0840, 0.1210]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Individual caller identity / coda-type preference confounding body size and tempo.
- **Next decisive test:** Test whether larger whales click slower in codas within fixed coda types across independent social units.



**Date normalization & correction history:** `S19A.csv` contains Hebrew month spellings (`מרץ` = `03`, `מאי` = `05`) that split `14` calendar dates into `18` raw `Date` strings (retaining `287` dual-tag links from `tools/coda-pairs.csv`, e.g., `sw090a`/`sw090b` on 31 March 2015). Both `score.py` and `check.py` now normalize `מרץ -> 03` and `מאי -> 05` (with an alias assertion) before selecting one tag view per calendar date, leaving `14` calendar dates and zero cross-tag duplicates. Original unnormalized run (preserved for transparency): raw Date labels (18 spellings).

## Reproduction

```bash
python3 -I experiments/s19a-ipi-vs-mean-ici/score.py --self-test
python3 -I experiments/s19a-ipi-vs-mean-ici/score.py --data-dir "$D" --json-out "$D/t4198.json"
python3 -I experiments/s19a-ipi-vs-mean-ici/check.py --data-dir "$D" --score-json "$D/t4198.json"
```
