# T-4134 · Partner closing interval (ICI_last) vs. recipient response latency in S19A (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 4; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; reused `S19A`)
- **PR:** [#4134](https://github.com/DenisSergeevitch/whales2human/pull/4134)
- **Frozen plan:** [`experiments/s19a-turn-partner-last-ici-vs-response-latency/plan.md`](../../experiments/s19a-turn-partner-last-ici-vs-response-latency/plan.md) (committed in `b9f14c658` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s19a-turn-partner-last-ici-vs-response-latency/score.py) · [`check.py`](../../experiments/s19a-turn-partner-last-ici-vs-response-latency/check.py) (`CHECK_PASS max_diff=2.776e-17`)
- **Dataset & earlier looks:** Reused `S19A` (`S19A.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`, one tag view per date across 14 calendar dates (normalized from 18 raw Date spellings) to avoid `T-3074` dual-tag duplicates). Earlier looks: T-1487, T-2524, T-3074, T-3388, T-3549, T-3572, T-3597, T-3635, T-4077, T-4078, T-4110–T-4114.

## Plain-language summary

In one-view-per-date `S19A` non-overlapping turns (`0 < gap <= 5.0 s`), does partner `A`'s final inter-click interval (`ICI_last_A`) predict recipient `B`'s response latency (`t_B_start - t_A_end`)? Across `14` qualifying calendar dates (`1063` items, after normalizing Hebrew month names `מרץ -> 03` and `מאי -> 05` before one-view-per-date selection), `P1` is **`-0.1664`** (`3/14` positive, `p = 0.0257`, 95% CI `[-0.3001, -0.0433]`). Guards: `G1` `-0.0882` (`U=13`, `p=0.4464`), `G2` `-0.1642` (`U=14`, `p=0.0272`), `G3` `-0.2670` (`U=11`, `p=0.0034`), `G4` `-0.1807` (`U=14`, `p=0.0307`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units (dates) | Turns | `mean_stat` | `p_val` | Pos dates | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (Non-overlapping turns (`0 < gap <= 5.0 s`, `ICI_last_A > 0`, `>= 6` turns/date).) | 14 | 1063 | `-0.1664` | `0.0257` | `3/14` | `[-0.3001, -0.0433]` |
| **`G1`** (Tighter response window `0 < gap <= 2.0 s` (`>= 6` turns/date).) | 13 | 446 | `-0.0882` | `0.4464` | `7/13` | `[-0.2929, 0.1020]` |
| **`G2`** (Exclude recording `sw061b00` (`>= 6` turns/date).) | 14 | 748 | `-0.1642` | `0.0272` | `3/14` | `[-0.2983, -0.0396]` |
| **`G3`** (Restricted to `Focal_B == 1` (`>= 6` turns/date).) | 11 | 373 | `-0.2670` | `0.0034` | `2/11` | `[-0.3743, -0.1476]` |
| **`G4`** (Restricted to `nClicks_A >= 5` (`>= 6` turns/date).) | 14 | 932 | `-0.1807` | `0.0307` | `4/14` | `[-0.3319, -0.0351]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Shared bout tempo (both `A`'s intervals and turn gaps slowing together during relaxed exchanges).
- **Next decisive test:** Test closing-interval vs. handover-latency coupling after subtracting bout-level mean tempo on new encounters.



**Date normalization & correction history:** `S19A.csv` contains Hebrew month spellings (`מרץ` = `03`, `מאי` = `05`) that split `14` calendar dates into `18` raw `Date` strings (retaining `287` dual-tag links from `tools/coda-pairs.csv`, e.g., `sw090a`/`sw090b` on 31 March 2015). Both `score.py` and `check.py` now normalize `מרץ -> 03` and `מאי -> 05` (with an alias assertion) before selecting one tag view per calendar date, leaving `14` calendar dates and zero cross-tag duplicates. Original unnormalized run (preserved for transparency): raw Date labels (18 spellings).



**`ICI_last` complete-sequence note:** `ICI_last` is the last available positive interval (on `sw061b` at `14509.4001 s`, 54 clicks are listed with 40 interval columns; on `sw085a` at `1223.6811 s`, the final interval for 7 clicks is missing). Restricting to complete sequences leaves `1,061` turns and `-0.1657` (`p = 0.0270`).

## Reproduction

```bash
python3 -I experiments/s19a-turn-partner-last-ici-vs-response-latency/score.py --self-test
python3 -I experiments/s19a-turn-partner-last-ici-vs-response-latency/score.py --data-dir "$D" --json-out "$D/t4134.json"
python3 -I experiments/s19a-turn-partner-last-ici-vs-response-latency/check.py --data-dir "$D" --score-json "$D/t4134.json"
```
