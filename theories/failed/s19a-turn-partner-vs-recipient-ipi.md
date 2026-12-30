# T-4195 · Partner vs. recipient median IPI (body-size proxy) coupling in S19A exchanges (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 4; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; reused `S19A`)
- **PR:** [#4195](https://github.com/DenisSergeevitch/whales2human/pull/4195)
- **Frozen plan:** [`experiments/s19a-turn-partner-vs-recipient-ipi/plan.md`](../../experiments/s19a-turn-partner-vs-recipient-ipi/plan.md) (committed in `23cce1037` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s19a-turn-partner-vs-recipient-ipi/score.py) · [`check.py`](../../experiments/s19a-turn-partner-vs-recipient-ipi/check.py) (`CHECK_PASS max_diff=2.776e-17`)
- **Dataset & earlier looks:** Reused `S19A` (`S19A.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`, one tag view per date across 14 calendar dates (normalized from 18 raw Date spellings) to avoid `T-3074` dual-tag duplicates; `65535` IPI filler excluded). Earlier looks: T-1487, T-2524, T-3074, T-3635, T-4077, T-4078, T-4114.

## Plain-language summary

In one-view-per-date `S19A` non-overlapping turns (`0 < gap <= 5.0 s`, same `REC` & `Bout`, `Whale_A != Whale_B`), does partner `A`'s median valid IPI (`[2.0, 9.0] ms`, excluding `65535` filler) correlate with recipient `B`'s median valid IPI within each recording date? Across `14` qualifying dates (`998` items, after normalizing Hebrew month names `מרץ -> 03` and `מאי -> 05` before one-view-per-date selection), `P1` is **`-0.2191`** (`3/14` positive, `p = 0.0263`, 95% CI `[-0.3820, -0.0652]`). Guards: `G1` `-0.1641` (`U=13`, `p=0.1891`), `G2` `-0.2251` (`U=14`, `p=0.0188`), `G3` `-0.0576` (`U=11`, `p=0.5572`), `G4` `-0.2225` (`U=14`, `p=0.0254`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units (dates) | Items | `mean_stat` | `p_val` | Pos dates | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (Non-overlapping turns (`0 < gap <= 5.0 s`, `>= 1` valid IPI in `[2.0, 9.0] ms` for both `A` and `B`, `>= 6` turns/date).) | 14 | 998 | `-0.2191` | `0.0263` | `3/14` | `[-0.3820, -0.0652]` |
| **`G1`** (Tighter response window `0 < gap <= 2.0 s`.) | 13 | 410 | `-0.1641` | `0.1891` | `5/13` | `[-0.3903, 0.0557]` |
| **`G2`** (Exclude recording `sw061b00` (`T-2524`).) | 14 | 713 | `-0.2251` | `0.0188` | `3/14` | `[-0.3884, -0.0673]` |
| **`G3`** (Restricted to focal tag wearer as recipient (`Focal_B == 1`).) | 11 | 357 | `-0.0576` | `0.5572` | `4/11` | `[-0.2391, 0.1181]` |
| **`G4`** (Require `>= 4` valid IPIs in `[2.0, 9.0] ms` for both `A` and `B`.) | 14 | 814 | `-0.2225` | `0.0254` | `4/14` | `[-0.3797, -0.0578]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Size-assortative social units (similar-sized whales traveling together) or within-bout propagation/multipath bias affecting both whales' IPI estimates.
- **Next decisive test:** Compare partner-recipient IPI correlation against within-date non-exchanging whale pairs on independent deployments.



**Date normalization & correction history:** `S19A.csv` contains Hebrew month spellings (`מרץ` = `03`, `מאי` = `05`) that split `14` calendar dates into `18` raw `Date` strings (retaining `287` dual-tag links from `tools/coda-pairs.csv`, e.g., `sw090a`/`sw090b` on 31 March 2015). Both `score.py` and `check.py` now normalize `מרץ -> 03` and `מאי -> 05` (with an alias assertion) before selecting one tag view per calendar date, leaving `14` calendar dates and zero cross-tag duplicates. Original unnormalized run (preserved for transparency): raw Date labels (18 spellings).

## Reproduction

```bash
python3 -I experiments/s19a-turn-partner-vs-recipient-ipi/score.py --self-test
python3 -I experiments/s19a-turn-partner-vs-recipient-ipi/score.py --data-dir "$D" --json-out "$D/t4195.json"
python3 -I experiments/s19a-turn-partner-vs-recipient-ipi/check.py --data-dir "$D" --score-json "$D/t4195.json"
```
