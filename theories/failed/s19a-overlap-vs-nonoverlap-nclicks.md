# T-4144 · Overlapping vs. non-overlapping exchange coda click count in S19A (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 4; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; reused `S19A`)
- **PR:** [#4144](https://github.com/DenisSergeevitch/whales2human/pull/4144)
- **Frozen plan:** [`experiments/s19a-overlap-vs-nonoverlap-nclicks/plan.md`](../../experiments/s19a-overlap-vs-nonoverlap-nclicks/plan.md) (committed in `087fe4e2d` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s19a-overlap-vs-nonoverlap-nclicks/score.py) · [`check.py`](../../experiments/s19a-overlap-vs-nonoverlap-nclicks/check.py) (`CHECK_PASS max_diff=0.000e+00`)
- **Dataset & earlier looks:** Reused `S19A` (`S19A.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`, one tag view per date across 14 calendar dates (normalized from 18 raw Date spellings) to avoid `T-3074` dual-tag duplicates). Earlier looks: T-1487, T-2524, T-3074, T-3388, T-3549, T-3572, T-3597, T-3635, T-4077, T-4078, T-4110–T-4114, T-4131–T-4135.

## Plain-language summary

In one-view-per-date `S19A`, do codas in overlapping pairs differ systematically in click count (`mean_nClicks_overlap - mean_nClicks_nonoverlap`) from codas in non-overlapping pairs? Across `12` qualifying calendar dates (`1291` items, after normalizing Hebrew month names `מרץ -> 03` and `מאי -> 05` before one-view-per-date selection), `P1` is **`0.2779`** (`8/12` positive, `p = 0.2593`, 95% CI `[-0.1503, 0.7224]`). Guards: `G1` `0.2266` (`U=12`, `p=0.3322`), `G2` `0.2694` (`U=12`, `p=0.2755`), `G3` `0.2195` (`U=10`, `p=0.5313`), `G4` `0.2195` (`U=10`, `p=0.5231`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units (dates) | Codas | `mean_stat` | `p_val` | Pos dates | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All paired codas (`nClicks >= 3`; `>= 3` per group per date).) | 12 | 1291 | `0.2779` | `0.2593` | `8/12` | `[-0.1503, 0.7224]` |
| **`G1`** (Restricted to `nClicks >= 4`.) | 12 | 1266 | `0.2266` | `0.3322` | `7/12` | `[-0.1844, 0.6455]` |
| **`G2`** (Exclude recording `sw061b00`.) | 12 | 975 | `0.2694` | `0.2755` | `8/12` | `[-0.1511, 0.7048]` |
| **`G3`** (Restricted to focal tag wearer (`Focal == 1`).) | 10 | 622 | `0.2195` | `0.5313` | `7/10` | `[-0.4456, 0.7594]` |
| **`G4`** (Initiator-only categories (`overlap_pair` vs. `non_overlap_pair`, excluding `reverse_*`).) | 10 | 622 | `0.2195` | `0.5231` | `7/10` | `[-0.4179, 0.7918]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Longer codas (more clicks) mechanically overlapping neighbors more often, or shared-click annotation artifacts (`T-2524`).
- **Next decisive test:** Test click-count differences between overlapping and non-overlapping codas after controlling for coda duration.



**Date normalization & correction history:** `S19A.csv` contains Hebrew month spellings (`מרץ` = `03`, `מאי` = `05`) that split `14` calendar dates into `18` raw `Date` strings (retaining `287` dual-tag links from `tools/coda-pairs.csv`, e.g., `sw090a`/`sw090b` on 31 March 2015). Both `score.py` and `check.py` now normalize `מרץ -> 03` and `מאי -> 05` (with an alias assertion) before selecting one tag view per calendar date, leaving `14` calendar dates and zero cross-tag duplicates. Original unnormalized run (preserved for transparency): raw Date labels (18 spellings).

## Reproduction

```bash
python3 -I experiments/s19a-overlap-vs-nonoverlap-nclicks/score.py --self-test
python3 -I experiments/s19a-overlap-vs-nonoverlap-nclicks/score.py --data-dir "$D" --json-out "$D/t4144.json"
python3 -I experiments/s19a-overlap-vs-nonoverlap-nclicks/check.py --data-dir "$D" --score-json "$D/t4144.json"
```
