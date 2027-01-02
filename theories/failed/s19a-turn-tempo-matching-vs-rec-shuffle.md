# T-4135 · Turn-level mean-ICI matching between partner and recipient vs. within-REC shuffle in S19A (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 4; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; reused `S19A`)
- **PR:** [#4135](https://github.com/DenisSergeevitch/whales2human/pull/4135)
- **Frozen plan:** [`experiments/s19a-turn-tempo-matching-vs-rec-shuffle/plan.md`](../../experiments/s19a-turn-tempo-matching-vs-rec-shuffle/plan.md) (committed in `a7b587ea3` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s19a-turn-tempo-matching-vs-rec-shuffle/score.py) · [`check.py`](../../experiments/s19a-turn-tempo-matching-vs-rec-shuffle/check.py) (`CHECK_PASS max_diff=0.000e+00`)
- **Dataset & earlier looks:** Reused `S19A` (`S19A.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`, one tag view per date across 14 calendar dates (normalized from 18 raw Date spellings) to avoid `T-3074` dual-tag duplicates). Earlier looks: T-1487, T-2524, T-3074, T-3388, T-3549, T-3572, T-3597, T-3635, T-4077, T-4078, T-4110–T-4114.

## Plain-language summary

In one-view-per-date `S19A` non-overlapping turns (`0 < gap <= 5.0 s`), does partner `A`'s mean click interval (`dur_A / (nClicks_A - 1)`) predict recipient `B`'s mean click interval (`dur_B / (nClicks_B - 1)`) above within-recording (`REC`) partner-permutation expectation? Across `14` qualifying calendar dates (`1063` items, after normalizing Hebrew month names `מרץ -> 03` and `מאי -> 05` before one-view-per-date selection), `P1` is **`0.3484`** (`12/14` positive, `p = 0.0035`, 95% CI `[0.1697, 0.5147]`). Guards: `G1` `0.3723` (`U=13`, `p=0.0037`), `G2` `0.3536` (`U=14`, `p=0.0035`), `G3` `0.2727` (`U=11`, `p=0.0690`), `G4` `-0.0697` (`U=14`, `p=0.2212`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units (dates) | Turns | `mean_stat` | `p_val` | Pos dates | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (Non-overlapping turns (`0 < gap <= 5.0 s`, `nClicks >= 3` for both, `>= 6` turns/date).) | 14 | 1063 | `0.3484` | `0.0035` | `12/14` | `[0.1697, 0.5147]` |
| **`G1`** (Tighter response window `0 < gap <= 2.0 s` (`>= 6` turns/date).) | 13 | 446 | `0.3723` | `0.0037` | `11/13` | `[0.1838, 0.5599]` |
| **`G2`** (Exclude recording `sw061b00` (`>= 6` turns/date).) | 14 | 748 | `0.3536` | `0.0035` | `12/14` | `[0.1792, 0.5180]` |
| **`G3`** (Restricted to `Focal_B == 1` (`>= 6` turns/date).) | 11 | 373 | `0.2727` | `0.0690` | `9/11` | `[0.0165, 0.5100]` |
| **`G4`** (Within-`REC` permutation baseline: subtract mean `rho` across 200 shuffles of `mean_ICI_A` within each `REC` (`>= 6` turns/date).) | 14 | 1063 | `-0.0697` | `0.2212` | `5/14` | `[-0.1769, 0.0296]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Shared bout-level coda type or shared behavioral state within the same recording (explicitly controlled in `G4` by subtracting the mean of 200 within-`REC` shuffles of `tempo_A`).
- **Next decisive test:** Test turn-by-turn tempo tracking on new dual-tag exchanges with direct-path acoustic arrival and prior-tempo controls.



**Date normalization & correction history:** `S19A.csv` contains Hebrew month spellings (`מרץ` = `03`, `מאי` = `05`) that split `14` calendar dates into `18` raw `Date` strings (retaining `287` dual-tag links from `tools/coda-pairs.csv`, e.g., `sw090a`/`sw090b` on 31 March 2015). Both `score.py` and `check.py` now normalize `מרץ -> 03` and `מאי -> 05` (with an alias assertion) before selecting one tag view per calendar date, leaving `14` calendar dates and zero cross-tag duplicates. Original unnormalized run (preserved for transparency): raw Date labels (18 spellings).

## Reproduction

```bash
python3 -I experiments/s19a-turn-tempo-matching-vs-rec-shuffle/score.py --self-test
python3 -I experiments/s19a-turn-tempo-matching-vs-rec-shuffle/score.py --data-dir "$D" --json-out "$D/t4135.json"
python3 -I experiments/s19a-turn-tempo-matching-vs-rec-shuffle/check.py --data-dir "$D" --score-json "$D/t4135.json"
```
