# T-4112 · Partner coda duration vs. recipient non-overlapping response latency in S19A (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 4; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; reused `S19A`)
- **PR:** [#4112](https://github.com/DenisSergeevitch/whales2human/pull/4112)
- **Frozen plan:** [`experiments/s19a-turn-response-latency-vs-partner-dur/plan.md`](../../experiments/s19a-turn-response-latency-vs-partner-dur/plan.md) (committed in `85e03c467` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s19a-turn-response-latency-vs-partner-dur/score.py) · [`check.py`](../../experiments/s19a-turn-response-latency-vs-partner-dur/check.py) (`CHECK_PASS max_diff=2.776e-17`)
- **Dataset & earlier looks:** Reused `S19A` (`S19A.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`, 3,933 rows across 14 calendar dates (normalized from 18 raw Date spellings) / 23 tags; Dominica Sperm Whale Project via Assayag et al.; one tag view per date to avoid `T-3074` dual-tag duplicates; `65535` IPI filler excluded). Earlier looks on `S19A`: T-1487, T-2524, T-3074, T-3388, T-3549, T-3572, T-3597, T-3635, T-4077, T-4078.

## Plain-language summary

In one-view-per-date `S19A` non-overlapping turns (`0 < t_B_start - t_A_end <= 5.0 s`, same `REC` & `Bout`, `Whale_A != Whale_B`), does partner `A`'s coda duration (`dur_A`) predict recipient `B`'s response latency (`t_B_start - t_A_end`)? Across `14` qualifying calendar dates (`1063` items, after normalizing Hebrew month names `מרץ -> 03` and `מאי -> 05` before one-view-per-date selection), `P1` is **`-0.1695`** (`4/14` positive, `p = 0.0287`, 95% CI `[-0.3024, -0.0443]`). Guards: `G1` `0.1126` (`U=13`, `p=0.2932`), `G2` `-0.1736` (`U=14`, `p=0.0220`), `G3` `-0.2037` (`U=11`, `p=0.0437`), `G4` `-0.1816` (`U=14`, `p=0.0085`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units (dates) | Turns | `mean_stat` | `p_val` | Pos dates | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All non-overlapping turns (`0 < gap <= 5.0 s`) (`>= 6` turns/date).) | 14 | 1063 | `-0.1695` | `0.0287` | `4/14` | `[-0.3024, -0.0443]` |
| **`G1`** (Tighter response window `0 < gap <= 2.0 s` (`>= 6` turns/date).) | 13 | 446 | `0.1126` | `0.2932` | `10/13` | `[-0.0907, 0.2939]` |
| **`G2`** (Exclude recording `sw061b00` (`>= 6` turns/date).) | 14 | 748 | `-0.1736` | `0.0220` | `4/14` | `[-0.2991, -0.0483]` |
| **`G3`** (Restricted to focal tag wearer as recipient (`Focal_B == 1`) (`>= 6` turns/date).) | 11 | 373 | `-0.2037` | `0.0437` | `3/11` | `[-0.3679, -0.0427]` |
| **`G4`** (Restricted to `nClicks_A >= 5` (`>= 6` turns/date).) | 14 | 932 | `-0.1816` | `0.0085` | `3/14` | `[-0.3032, -0.0655]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Fixed-rhythm call-start periodicity (if `B` calls on its own clock, longer `dur_A` mechanically shortens `t_B_start - t_A_end`), or shared bout tempo.
- **Next decisive test:** Compare response latency against a start-to-start periodic clock model for `B` on new paired-tag recordings.



**Date normalization & correction history:** `S19A.csv` contains Hebrew month spellings (`מרץ` = `03`, `מאי` = `05`) that split `14` calendar dates into `18` raw `Date` strings (retaining `287` dual-tag links from `tools/coda-pairs.csv`, e.g., `sw090a`/`sw090b` on 31 March 2015). Both `score.py` and `check.py` now normalize `מרץ -> 03` and `מאי -> 05` (with an alias assertion) before selecting one tag view per calendar date, leaving `14` calendar dates and zero cross-tag duplicates. Original unnormalized run (preserved for transparency): raw Date labels (18 spellings).

## Reproduction

```bash
python3 -I experiments/s19a-turn-response-latency-vs-partner-dur/score.py --self-test
python3 -I experiments/s19a-turn-response-latency-vs-partner-dur/score.py --data-dir "$D" --json-out "$D/t4112.json"
python3 -I experiments/s19a-turn-response-latency-vs-partner-dur/check.py --data-dir "$D" --score-json "$D/t4112.json"
```
