# T-4113 · Partner opening interval (ICI1) vs. recipient next-turn ICI1 change in S19A (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 4; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; reused `S19A`)
- **PR:** [#4113](https://github.com/DenisSergeevitch/whales2human/pull/4113)
- **Frozen plan:** [`experiments/s19a-turn-ici1-change-from-partner/plan.md`](../../experiments/s19a-turn-ici1-change-from-partner/plan.md) (committed in `751ce6d2c` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s19a-turn-ici1-change-from-partner/score.py) · [`check.py`](../../experiments/s19a-turn-ici1-change-from-partner/check.py) (`CHECK_PASS max_diff=5.551e-17`)
- **Dataset & earlier looks:** Reused `S19A` (`S19A.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`, 3,933 rows across 14 calendar dates (normalized from 18 raw Date spellings) / 23 tags; Dominica Sperm Whale Project via Assayag et al.; one tag view per date to avoid `T-3074` dual-tag duplicates; `65535` IPI filler excluded). Earlier looks on `S19A`: T-1487, T-2524, T-3074, T-3388, T-3549, T-3572, T-3597, T-3635, T-4077, T-4078.

## Plain-language summary

In one-view-per-date `S19A` non-overlapping turns (`0 < t_B_start - t_A_end <= 5.0 s`, same `REC` & `Bout`, `Whale_A != Whale_B`), does partner `A`'s opening interval relative to `B`'s prior opening interval (`ln(ICI1_A / ICI1_B_prev)`) predict `B`'s next opening-interval change (`ln(ICI1_B_next / ICI1_B_prev)`) beyond partner-permutation expectation? Across `14` qualifying calendar dates (`964` items, after normalizing Hebrew month names `מרץ -> 03` and `מאי -> 05` before one-view-per-date selection), `P1` is **`0.3276`** (`12/14` positive, `p = 0.0017`, 95% CI `[0.1746, 0.4871]`). Guards: `G1` `0.3398` (`U=12`, `p=0.0111`), `G2` `0.3234` (`U=14`, `p=0.0019`), `G3` `0.4021` (`U=10`, `p=0.0026`), `G4` `0.1239` (`U=14`, `p=0.0480`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units (dates) | Turns | `mean_stat` | `p_val` | Pos dates | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All non-overlapping turns (`0 < gap <= 5.0 s`) with `B` having a prior coda in the same `REC` & `Bout` (`>= 6` turns/date).) | 14 | 964 | `0.3276` | `0.0017` | `12/14` | `[0.1746, 0.4871]` |
| **`G1`** (Tighter response window `0 < gap <= 2.0 s` (`>= 6` turns/date).) | 12 | 397 | `0.3398` | `0.0111` | `9/12` | `[0.1375, 0.5197]` |
| **`G2`** (Exclude recording `sw061b00` (`>= 6` turns/date).) | 14 | 680 | `0.3234` | `0.0019` | `12/14` | `[0.1687, 0.4820]` |
| **`G3`** (Restricted to focal tag wearer as recipient (`Focal_B == 1`) (`>= 6` turns/date).) | 10 | 339 | `0.4021` | `0.0026` | `10/10` | `[0.3055, 0.5066]` |
| **`G4`** (Partner-permutation baseline: subtract within-date mean `rho` across 200 deterministic shuffles of `ICI1_A` (`>= 6` turns/date).) | 14 | 964 | `0.1239` | `0.0480` | `11/14` | `[0.0183, 0.2356]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Mechanical shared-denominator `ICI1_B_prev` coupling (explicitly subtracted in `G4` via 200 within-date partner shuffles) or shared bout rhythm.
- **Next decisive test:** Test partner-induced tempo shift on independent multi-whale exchanges with verified caller separation.



**Date normalization & correction history:** `S19A.csv` contains Hebrew month spellings (`מרץ` = `03`, `מאי` = `05`) that split `14` calendar dates into `18` raw `Date` strings (retaining `287` dual-tag links from `tools/coda-pairs.csv`, e.g., `sw090a`/`sw090b` on 31 March 2015). Both `score.py` and `check.py` now normalize `מרץ -> 03` and `מאי -> 05` (with an alias assertion) before selecting one tag view per calendar date, leaving `14` calendar dates and zero cross-tag duplicates. Original unnormalized run (preserved for transparency): raw Date labels (18 spellings).

## Reproduction

```bash
python3 -I experiments/s19a-turn-ici1-change-from-partner/score.py --self-test
python3 -I experiments/s19a-turn-ici1-change-from-partner/score.py --data-dir "$D" --json-out "$D/t4113.json"
python3 -I experiments/s19a-turn-ici1-change-from-partner/check.py --data-dir "$D" --score-json "$D/t4113.json"
```
