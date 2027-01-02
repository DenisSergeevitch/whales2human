# T-4131 · Same-type vs. different-type non-overlapping response latency in S19A (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 4; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; reused `S19A`)
- **PR:** [#4131](https://github.com/DenisSergeevitch/whales2human/pull/4131)
- **Frozen plan:** [`experiments/s19a-turn-same-type-vs-response-latency/plan.md`](../../experiments/s19a-turn-same-type-vs-response-latency/plan.md) (committed in `fdc92d3a3` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s19a-turn-same-type-vs-response-latency/score.py) · [`check.py`](../../experiments/s19a-turn-same-type-vs-response-latency/check.py) (`CHECK_PASS max_diff=2.776e-17`)
- **Dataset & earlier looks:** Reused `S19A` (`S19A.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`, one tag view per date across 14 calendar dates (normalized from 18 raw Date spellings) to avoid `T-3074` dual-tag duplicates). Earlier looks: T-1487, T-2524, T-3074, T-3388, T-3549, T-3572, T-3597, T-3635, T-4077, T-4078, T-4110–T-4114.

## Plain-language summary

In one-view-per-date `S19A` non-overlapping turns (`0 < t_B_start - t_A_end <= 5.0 s`, same `REC` & `Bout`, `Whale_A != Whale_B`), does `ln(median_gap_same_type / median_gap_diff_type)` (comparing `guy_coda_type_B == guy_coda_type_A` vs. different) differ systematically from zero across recording dates? Across `11` qualifying calendar dates (`1007` items, after normalizing Hebrew month names `מרץ -> 03` and `מאי -> 05` before one-view-per-date selection), `P1` is **`-0.0447`** (`3/11` positive, `p = 0.5913`, 95% CI `[-0.1984, 0.1138]`). Guards: `G1` `-0.0939` (`U=7`, `p=0.8133`), `G2` `-0.0802` (`U=11`, `p=0.4187`), `G3` `-0.0292` (`U=7`, `p=0.7738`), `G4` `-0.0083` (`U=10`, `p=0.9188`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units (dates) | Turns | `mean_stat` | `p_val` | Pos dates | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (Non-overlapping turns (`0 < gap <= 5.0 s`, non-empty `guy_coda_type`, `>= 3` same & `>= 3` diff per date).) | 11 | 1007 | `-0.0447` | `0.5913` | `3/11` | `[-0.1984, 0.1138]` |
| **`G1`** (Tighter response window `0 < gap <= 2.0 s` (`>= 3` same & `>= 3` diff per date).) | 7 | 399 | `-0.0939` | `0.8133` | `4/7` | `[-0.7716, 0.6035]` |
| **`G2`** (Exclude recording `sw061b00` (`>= 3` same & `>= 3` diff per date).) | 11 | 692 | `-0.0802` | `0.4187` | `3/11` | `[-0.2542, 0.0993]` |
| **`G3`** (Restricted to focal tag wearer as recipient (`Focal_B == 1`) (`>= 3` same & `>= 3` diff per date).) | 7 | 338 | `-0.0292` | `0.7738` | `2/7` | `[-0.1962, 0.1507]` |
| **`G4`** (Restricted to `nClicks_A >= 4` and `nClicks_B >= 4` (`>= 3` same & `>= 3` diff per date).) | 10 | 951 | `-0.0083` | `0.9188` | `3/10` | `[-0.1563, 0.1502]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Common coda types occurring in denser, faster-paced bouts regardless of active type matching.
- **Next decisive test:** Compare same-type vs. different-type response latency within fixed bout call-rate bins on independent paired deployments.



**Date normalization & correction history:** `S19A.csv` contains Hebrew month spellings (`מרץ` = `03`, `מאי` = `05`) that split `14` calendar dates into `18` raw `Date` strings (retaining `287` dual-tag links from `tools/coda-pairs.csv`, e.g., `sw090a`/`sw090b` on 31 March 2015). Both `score.py` and `check.py` now normalize `מרץ -> 03` and `מאי -> 05` (with an alias assertion) before selecting one tag view per calendar date, leaving `14` calendar dates and zero cross-tag duplicates. Original unnormalized run (preserved for transparency): raw Date labels (18 spellings).

## Reproduction

```bash
python3 -I experiments/s19a-turn-same-type-vs-response-latency/score.py --self-test
python3 -I experiments/s19a-turn-same-type-vs-response-latency/score.py --data-dir "$D" --json-out "$D/t4131.json"
python3 -I experiments/s19a-turn-same-type-vs-response-latency/check.py --data-dir "$D" --score-json "$D/t4131.json"
```
