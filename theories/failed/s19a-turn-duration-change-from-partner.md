# T-4110 · Partner coda duration vs. recipient next-turn duration change in S19A (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 4; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; reused `S19A`)
- **PR:** [#4110](https://github.com/DenisSergeevitch/whales2human/pull/4110)
- **Frozen plan:** [`experiments/s19a-turn-duration-change-from-partner/plan.md`](../../experiments/s19a-turn-duration-change-from-partner/plan.md) (committed in `5daf86842` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s19a-turn-duration-change-from-partner/score.py) · [`check.py`](../../experiments/s19a-turn-duration-change-from-partner/check.py) (`CHECK_PASS max_diff=5.551e-17`)
- **Dataset & earlier looks:** Reused `S19A` (`S19A.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`, 3,933 rows across 14 calendar dates (normalized from 18 raw Date spellings) / 23 tags; Dominica Sperm Whale Project via Assayag et al.; one tag view per date to avoid `T-3074` dual-tag duplicates; `65535` IPI filler excluded). Earlier looks on `S19A`: T-1487, T-2524, T-3074, T-3388, T-3549, T-3572, T-3597, T-3635, T-4077, T-4078.

## Plain-language summary

In one-view-per-date `S19A` non-overlapping turns (`0 < t_B_start - t_A_end <= 5.0 s`, same `REC` & `Bout`, `Whale_A != Whale_B`), does partner `A`'s duration relative to recipient `B`'s prior coda (`ln(dur_A / dur_B_prev)`) predict `B`'s next duration change (`ln(dur_B_next / dur_B_prev)`)? Across `14` qualifying calendar dates (`964` items, after normalizing Hebrew month names `מרץ -> 03` and `מאי -> 05` before one-view-per-date selection), `P1` is **`0.2706`** (`12/14` positive, `p = 0.0006`, 95% CI `[0.1817, 0.3563]`). Guards: `G1` `0.3151` (`U=12`, `p=0.0032`), `G2` `0.2666` (`U=14`, `p=0.0004`), `G3` `0.2577` (`U=10`, `p=0.0113`), `G4` `0.0810` (`U=14`, `p=0.0437`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units (dates) | Turns | `mean_stat` | `p_val` | Pos dates | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All non-overlapping turns (`0 < gap <= 5.0 s`) with `B` having a prior coda in the same `REC` & `Bout` (`>= 6` turns/date).) | 14 | 964 | `0.2706` | `0.0006` | `12/14` | `[0.1817, 0.3563]` |
| **`G1`** (Tighter response window `0 < gap <= 2.0 s` (`>= 6` turns/date).) | 12 | 397 | `0.3151` | `0.0032` | `10/12` | `[0.1615, 0.4697]` |
| **`G2`** (Exclude recording `sw061b00` (`T-2524` ambiguous label 2) (`>= 6` turns/date).) | 14 | 680 | `0.2666` | `0.0004` | `12/14` | `[0.1761, 0.3577]` |
| **`G3`** (Restricted to focal tag wearer as recipient (`Focal_B == 1`) (`>= 6` turns/date).) | 10 | 339 | `0.2577` | `0.0113` | `8/10` | `[0.1239, 0.3806]` |
| **`G4`** (Partner-permutation baseline: within each date, subtract the mean `rho` across 200 deterministic shuffles of `dur_A` (removes mechanical `1/dur_B_prev` shared-denominator coupling) (`>= 6` turns/date).) | 14 | 964 | `0.0810` | `0.0437` | `11/14` | `[0.0120, 0.1465]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Shared bout-level tempo drift, regression to the mean via `dur_B_prev` appearing in both numerator/denominator (explicitly checked against a within-date partner-shuffle null in `G4`), or misassigned local whale roles.
- **Next decisive test:** Test partner-driven duration adjustment on new multi-tag exchanges with verified caller separation and direct-path acoustic arrival checks.



**Date normalization & correction history:** `S19A.csv` contains Hebrew month spellings (`מרץ` = `03`, `מאי` = `05`) that split `14` calendar dates into `18` raw `Date` strings (retaining `287` dual-tag links from `tools/coda-pairs.csv`, e.g., `sw090a`/`sw090b` on 31 March 2015). Both `score.py` and `check.py` now normalize `מרץ -> 03` and `מאי -> 05` (with an alias assertion) before selecting one tag view per calendar date, leaving `14` calendar dates and zero cross-tag duplicates. Original unnormalized run (preserved for transparency): raw Date labels (18 spellings).

## Reproduction

```bash
python3 -I experiments/s19a-turn-duration-change-from-partner/score.py --self-test
python3 -I experiments/s19a-turn-duration-change-from-partner/score.py --data-dir "$D" --json-out "$D/t4110.json"
python3 -I experiments/s19a-turn-duration-change-from-partner/check.py --data-dir "$D" --score-json "$D/t4110.json"
```
