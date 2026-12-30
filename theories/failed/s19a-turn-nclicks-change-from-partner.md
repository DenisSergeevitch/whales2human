# T-4111 · Partner click count vs. recipient next-turn click-count shift in S19A (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 4; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; reused `S19A`)
- **PR:** [#4111](https://github.com/DenisSergeevitch/whales2human/pull/4111)
- **Frozen plan:** [`experiments/s19a-turn-nclicks-change-from-partner/plan.md`](../../experiments/s19a-turn-nclicks-change-from-partner/plan.md) (committed in `8dab07483` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s19a-turn-nclicks-change-from-partner/score.py) · [`check.py`](../../experiments/s19a-turn-nclicks-change-from-partner/check.py) (`CHECK_PASS max_diff=0.000e+00`)
- **Dataset & earlier looks:** Reused `S19A` (`S19A.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`, 3,933 rows across 14 calendar dates (normalized from 18 raw Date spellings) / 23 tags; Dominica Sperm Whale Project via Assayag et al.; one tag view per date to avoid `T-3074` dual-tag duplicates; `65535` IPI filler excluded). Earlier looks on `S19A`: T-1487, T-2524, T-3074, T-3388, T-3549, T-3572, T-3597, T-3635, T-4077, T-4078.

## Plain-language summary

In one-view-per-date `S19A` non-overlapping turns (`0 < t_B_start - t_A_end <= 5.0 s`, same `REC` & `Bout`, `Whale_A != Whale_B`), does partner `A`'s click count minus `B`'s prior click count (`nClicks_A - nClicks_B_prev`) predict `B`'s next click-count shift (`nClicks_B_next - nClicks_B_prev`) beyond within-date partner-permutation expectation? Across `14` qualifying calendar dates (`964` items, after normalizing Hebrew month names `מרץ -> 03` and `מאי -> 05` before one-view-per-date selection), `P1` is **`0.3585`** (`13/14` positive, `p = 0.0008`, 95% CI `[0.2074, 0.5260]`). Guards: `G1` `0.3398` (`U=10`, `p=0.0037`), `G2` `0.3545` (`U=14`, `p=0.0011`), `G3` `0.3280` (`U=10`, `p=0.0090`), `G4` `-0.0263` (`U=14`, `p=0.2464`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units (dates) | Turns | `mean_stat` | `p_val` | Pos dates | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All non-overlapping turns (`0 < gap <= 5.0 s`) with `B` having a prior coda in the same `REC` & `Bout` (`>= 6` turns/date).) | 14 | 964 | `0.3585` | `0.0008` | `13/14` | `[0.2074, 0.5260]` |
| **`G1`** (Tighter response window `0 < gap <= 2.0 s` (`>= 6` turns/date).) | 10 | 368 | `0.3398` | `0.0037` | `9/10` | `[0.2091, 0.4602]` |
| **`G2`** (Exclude recording `sw061b00` (`>= 6` turns/date).) | 14 | 680 | `0.3545` | `0.0011` | `13/14` | `[0.2006, 0.5174]` |
| **`G3`** (Restricted to focal tag wearer as recipient (`Focal_B == 1`) (`>= 6` turns/date).) | 10 | 339 | `0.3280` | `0.0090` | `8/10` | `[0.1380, 0.5403]` |
| **`G4`** (Partner-permutation baseline: subtract within-date mean `rho` across 200 deterministic shuffles of `nClicks_A` (`>= 6` turns/date).) | 14 | 964 | `-0.0263` | `0.2464` | `4/14` | `[-0.0693, 0.0137]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Mechanical shared-term correlation via `-nClicks_B_prev` (explicitly removed in `G4` via within-date partner shuffles) or shared bout coda-type uniformity.
- **Next decisive test:** Test whether a partner's coda length predicts a recipient's switch to a new coda type on independent paired deployments.



**Date normalization & correction history:** `S19A.csv` contains Hebrew month spellings (`מרץ` = `03`, `מאי` = `05`) that split `14` calendar dates into `18` raw `Date` strings (retaining `287` dual-tag links from `tools/coda-pairs.csv`, e.g., `sw090a`/`sw090b` on 31 March 2015). Both `score.py` and `check.py` now normalize `מרץ -> 03` and `מאי -> 05` (with an alias assertion) before selecting one tag view per calendar date, leaving `14` calendar dates and zero cross-tag duplicates. Original unnormalized run (preserved for transparency): raw Date labels (18 spellings).

**Additional clarifications:** `score.py` line 173 applies the `>= 3` clicks minimum to all three calls in the turn triplet (`a`, `b`, `b_prev`). Temporal non-overlap between turns does not establish acoustic arrival or independently verify caller identity.

## Reproduction

```bash
python3 -I experiments/s19a-turn-nclicks-change-from-partner/score.py --self-test
python3 -I experiments/s19a-turn-nclicks-change-from-partner/score.py --data-dir "$D" --json-out "$D/t4111.json"
python3 -I experiments/s19a-turn-nclicks-change-from-partner/check.py --data-dir "$D" --score-json "$D/t4111.json"
```
