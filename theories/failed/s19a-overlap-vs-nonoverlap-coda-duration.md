# T-4143 · Overlapping vs. non-overlapping exchange coda duration in S19A (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 4; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; reused `S19A`)
- **PR:** [#4143](https://github.com/DenisSergeevitch/whales2human/pull/4143)
- **Frozen plan:** [`experiments/s19a-overlap-vs-nonoverlap-coda-duration/plan.md`](../../experiments/s19a-overlap-vs-nonoverlap-coda-duration/plan.md) (committed in `37ee37644` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s19a-overlap-vs-nonoverlap-coda-duration/score.py) · [`check.py`](../../experiments/s19a-overlap-vs-nonoverlap-coda-duration/check.py) (`CHECK_PASS max_diff=0.000e+00`)
- **Dataset & earlier looks:** Reused `S19A` (`S19A.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`, one tag view per date across 14 calendar dates (normalized from 18 raw Date spellings) to avoid `T-3074` dual-tag duplicates). Earlier looks: T-1487, T-2524, T-3074, T-3388, T-3549, T-3572, T-3597, T-3635, T-4077, T-4078, T-4110–T-4114, T-4131–T-4135.

## Plain-language summary

In one-view-per-date `S19A`, do codas labeled in overlapping pairs (`overlap_pair` / `reverse_overlap_pair`) differ systematically in duration from non-overlapping pair codas (`non_overlap_pair` / `reverse_non_overlap_pair`), measured by within-date `ln(median_dur_overlap / median_dur_nonoverlap)`? Across `12` qualifying calendar dates (`1291` items, after normalizing Hebrew month names `מרץ -> 03` and `מאי -> 05` before one-view-per-date selection), `P1` is **`0.1881`** (`9/12` positive, `p = 0.0070`, 95% CI `[0.0376, 0.4134]`). Guards: `G1` `0.1529` (`U=12`, `p=0.0063`), `G2` `0.1861` (`U=12`, `p=0.0083`), `G3` `0.1077` (`U=10`, `p=0.5343`), `G4` `0.0335` (`U=11`, `p=0.0479`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units (dates) | Codas | `mean_stat` | `p_val` | Pos dates | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All paired codas (`nClicks >= 3`, `Duration > 0`; `>= 3` per group per date).) | 12 | 1291 | `0.1881` | `0.0070` | `9/12` | `[0.0376, 0.4134]` |
| **`G1`** (Restricted to `nClicks >= 4` (`>= 3` per group per date).) | 12 | 1266 | `0.1529` | `0.0063` | `9/12` | `[0.0328, 0.3609]` |
| **`G2`** (Exclude recording `sw061b00` (`T-2524`).) | 12 | 975 | `0.1861` | `0.0083` | `9/12` | `[0.0381, 0.4072]` |
| **`G3`** (Restricted to focal tag wearer (`Focal == 1`).) | 10 | 622 | `0.1077` | `0.5343` | `6/10` | `[-0.0294, 0.3388]` |
| **`G4`** (Fixed click count `nClicks == 5`.) | 11 | 989 | `0.0335` | `0.0479` | `9/11` | `[0.0057, 0.0604]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Mechanical duration bias (longer codas are more likely to overlap a neighbor's call by chance) and overlapping-click annotation artifacts (`T-2524`, ~1 in 5 overlapping pairs sharing a click).
- **Next decisive test:** Compare overlapping vs. non-overlapping coda durations against a time-shift null that accounts for duration-dependent overlap probability.



**Date normalization & correction history:** `S19A.csv` contains Hebrew month spellings (`מרץ` = `03`, `מאי` = `05`) that split `14` calendar dates into `18` raw `Date` strings (retaining `287` dual-tag links from `tools/coda-pairs.csv`, e.g., `sw090a`/`sw090b` on 31 March 2015). Both `score.py` and `check.py` now normalize `מרץ -> 03` and `מאי -> 05` (with an alias assertion) before selecting one tag view per calendar date, leaving `14` calendar dates and zero cross-tag duplicates. Original unnormalized run (preserved for transparency): raw Date labels (18 spellings).

## Reproduction

```bash
python3 -I experiments/s19a-overlap-vs-nonoverlap-coda-duration/score.py --self-test
python3 -I experiments/s19a-overlap-vs-nonoverlap-coda-duration/score.py --data-dir "$D" --json-out "$D/t4143.json"
python3 -I experiments/s19a-overlap-vs-nonoverlap-coda-duration/check.py --data-dir "$D" --score-json "$D/t4143.json"
```
