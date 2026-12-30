# T-4133 · Intervening partner coda duration vs. recipient self-to-self interval in S19A (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 4; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; reused `S19A`)
- **PR:** [#4133](https://github.com/DenisSergeevitch/whales2human/pull/4133)
- **Frozen plan:** [`experiments/s19a-turn-partner-dur-vs-b-self-interval/plan.md`](../../experiments/s19a-turn-partner-dur-vs-b-self-interval/plan.md) (committed in `befdfd18e` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s19a-turn-partner-dur-vs-b-self-interval/score.py) · [`check.py`](../../experiments/s19a-turn-partner-dur-vs-b-self-interval/check.py) (`CHECK_PASS max_diff=2.776e-17`)
- **Dataset & earlier looks:** Reused `S19A` (`S19A.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`, one tag view per date across 14 calendar dates (normalized from 18 raw Date spellings) to avoid `T-3074` dual-tag duplicates). Earlier looks: T-1487, T-2524, T-3074, T-3388, T-3549, T-3572, T-3597, T-3635, T-4077, T-4078, T-4110–T-4114.

## Plain-language summary

When recipient `B` has a prior coda in the same `(REC, Bout)` and an intervening non-overlapping partner call `A` (`0 < t_B_next - t_A_end <= 5.0 s` and `t_A_start > t_B_prev_end`), does `dur_A` predict `B`'s self-to-self inter-coda interval (`t_B_next - t_B_prev_end`)? Across `13` qualifying calendar dates (`550` items, after normalizing Hebrew month names `מרץ -> 03` and `מאי -> 05` before one-view-per-date selection), `P1` is **`0.2308`** (`10/13` positive, `p = 0.0118`, 95% CI `[0.0813, 0.3573]`). Guards: `G1` `0.2582` (`U=12`, `p=0.0149`), `G2` `0.2291` (`U=13`, `p=0.0124`), `G3` `0.3913` (`U=7`, `p=0.0297`), `G4` `0.1874` (`U=12`, `p=0.0284`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units (dates) | Turns | `mean_stat` | `p_val` | Pos dates | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (Intervening non-overlapping `A` (`t_A_start > t_B_prev_end` and `0 < t_B_next - t_A_end <= 5.0 s`, `>= 6` turns/date).) | 13 | 550 | `0.2308` | `0.0118` | `10/13` | `[0.0813, 0.3573]` |
| **`G1`** (Tighter response window `0 < t_B_next - t_A_end <= 2.0 s` (`>= 6` turns/date).) | 12 | 334 | `0.2582` | `0.0149` | `10/12` | `[0.0897, 0.4123]` |
| **`G2`** (Exclude recording `sw061b00` (`>= 6` turns/date).) | 13 | 372 | `0.2291` | `0.0124` | `9/13` | `[0.0823, 0.3594]` |
| **`G3`** (Restricted to `Focal_B == 1` (`>= 6` turns/date).) | 7 | 158 | `0.3913` | `0.0297` | `6/7` | `[0.1879, 0.5758]` |
| **`G4`** (Restricted to `nClicks_A >= 5` (`>= 6` turns/date).) | 12 | 477 | `0.1874` | `0.0284` | `9/12` | `[0.0485, 0.3089]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Mechanical lower-bound truncation (`t_B_next - t_B_prev_end > dur_A` whenever `A` fits strictly between `B_prev` and `B_next`).
- **Next decisive test:** Compare `B`'s self-interval with an intervening `A` against matched `B` self-intervals with no intervening call on new deployments.



**Date normalization & correction history:** `S19A.csv` contains Hebrew month spellings (`מרץ` = `03`, `מאי` = `05`) that split `14` calendar dates into `18` raw `Date` strings (retaining `287` dual-tag links from `tools/coda-pairs.csv`, e.g., `sw090a`/`sw090b` on 31 March 2015). Both `score.py` and `check.py` now normalize `מרץ -> 03` and `מאי -> 05` (with an alias assertion) before selecting one tag view per calendar date, leaving `14` calendar dates and zero cross-tag duplicates. Original unnormalized run (preserved for transparency): raw Date labels (18 spellings).

## Reproduction

```bash
python3 -I experiments/s19a-turn-partner-dur-vs-b-self-interval/score.py --self-test
python3 -I experiments/s19a-turn-partner-dur-vs-b-self-interval/score.py --data-dir "$D" --json-out "$D/t4133.json"
python3 -I experiments/s19a-turn-partner-dur-vs-b-self-interval/check.py --data-dir "$D" --score-json "$D/t4133.json"
```
