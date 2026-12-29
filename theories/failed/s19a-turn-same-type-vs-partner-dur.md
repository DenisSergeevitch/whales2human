# T-4132 · Partner coda duration on same-type vs. different-type turns in S19A (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 4; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; reused `S19A`)
- **PR:** [#4132](https://github.com/DenisSergeevitch/whales2human/pull/4132)
- **Frozen plan:** [`experiments/s19a-turn-same-type-vs-partner-dur/plan.md`](../../experiments/s19a-turn-same-type-vs-partner-dur/plan.md) (committed in `005ab707f` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s19a-turn-same-type-vs-partner-dur/score.py) · [`check.py`](../../experiments/s19a-turn-same-type-vs-partner-dur/check.py) (`CHECK_PASS max_diff=2.776e-17`)
- **Dataset & earlier looks:** Reused `S19A` (`S19A.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`, one tag view per date across 14 calendar dates (normalized from 18 raw Date spellings) to avoid `T-3074` dual-tag duplicates). Earlier looks: T-1487, T-2524, T-3074, T-3388, T-3549, T-3572, T-3597, T-3635, T-4077, T-4078, T-4110–T-4114.

## Plain-language summary

In one-view-per-date `S19A` non-overlapping turns (`0 < gap <= 5.0 s`), does partner `A`'s coda duration differ between same-type and different-type responses (`ln(median_durA_same / median_durA_diff)`)? Across `11` qualifying calendar dates (`1007` items, after normalizing Hebrew month names `מרץ -> 03` and `מאי -> 05` before one-view-per-date selection), `P1` is **`0.1632`** (`8/11` positive, `p = 0.2948`, 95% CI `[-0.1220, 0.4239]`). Guards: `G1` `0.1624` (`U=7`, `p=0.5140`), `G2` `0.1656` (`U=11`, `p=0.2835`), `G3` `-0.0119` (`U=7`, `p=0.9681`), `G4` `0.1669` (`U=11`, `p=0.2654`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units (dates) | Turns | `mean_stat` | `p_val` | Pos dates | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (Non-overlapping turns (`0 < gap <= 5.0 s`, `guy_coda_type`, `>= 3` same & `>= 3` diff per date).) | 11 | 1007 | `0.1632` | `0.2948` | `8/11` | `[-0.1220, 0.4239]` |
| **`G1`** (Tighter response window `0 < gap <= 2.0 s`.) | 7 | 399 | `0.1624` | `0.5140` | `5/7` | `[-0.2844, 0.5944]` |
| **`G2`** (Exclude recording `sw061b00`.) | 11 | 692 | `0.1656` | `0.2835` | `8/11` | `[-0.1121, 0.4219]` |
| **`G3`** (Restricted to `Focal_B == 1`.) | 7 | 338 | `-0.0119` | `0.9681` | `5/7` | `[-0.4683, 0.4042]` |
| **`G4`** (Use `decision_tree_coda_type` instead of `guy_coda_type`.) | 11 | 1007 | `0.1669` | `0.2654` | `8/11` | `[-0.1261, 0.4187]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Frequency-weighted coda-type durations (the most common coda type in a bout having both higher match probability and a characteristic duration).
- **Next decisive test:** Test whether partner duration predicts type-switching within fixed partner coda types on new encounters.



**Date normalization & correction history:** `S19A.csv` contains Hebrew month spellings (`מרץ` = `03`, `מאי` = `05`) that split `14` calendar dates into `18` raw `Date` strings (retaining `287` dual-tag links from `tools/coda-pairs.csv`, e.g., `sw090a`/`sw090b` on 31 March 2015). Both `score.py` and `check.py` now normalize `מרץ -> 03` and `מאי -> 05` (with an alias assertion) before selecting one tag view per calendar date, leaving `14` calendar dates and zero cross-tag duplicates. Original unnormalized run (preserved for transparency): raw Date labels (18 spellings).

## Reproduction

```bash
python3 -I experiments/s19a-turn-same-type-vs-partner-dur/score.py --self-test
python3 -I experiments/s19a-turn-same-type-vs-partner-dur/score.py --data-dir "$D" --json-out "$D/t4132.json"
python3 -I experiments/s19a-turn-same-type-vs-partner-dur/check.py --data-dir "$D" --score-json "$D/t4132.json"
```
