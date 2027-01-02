# T-4170 · Same-caller vs. cross-caller lag-1 mean-ICI persistence in S19A (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 4; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; reused `S19A`)
- **PR:** [#4170](https://github.com/DenisSergeevitch/whales2human/pull/4170) (follows up `T-4160`)
- **Frozen plan:** [`experiments/s19a-same-vs-cross-caller-mean-ici-lag1/plan.md`](../../experiments/s19a-same-vs-cross-caller-mean-ici-lag1/plan.md) (committed in `5a9974f37` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s19a-same-vs-cross-caller-mean-ici-lag1/score.py) · [`check.py`](../../experiments/s19a-same-vs-cross-caller-mean-ici-lag1/check.py) (`CHECK_PASS max_diff=1.110e-16`)
- **Dataset & earlier looks:** Reused `S19A` (`S19A.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`, one tag view per date across 14 calendar dates (normalized from 18 raw Date spellings) to avoid `T-3074` dual-tag duplicates). Earlier looks: T-1487, T-2524, T-3074, T-3388, T-4077, T-4078, T-4110–T-4114, T-4131–T-4135, T-4143–T-4147, T-4158–T-4162.

## Plain-language summary

Following up `T-4160`, does same-caller lag-1 Spearman persistence of mean click interval (`Duration / (nClicks - 1)`) exceed cross-caller lag-1 persistence (`rho_same - rho_cross`) in one-view-per-date `S19A`? Across `14` qualifying calendar dates (`1989` items, after normalizing Hebrew month names `מרץ -> 03` and `מאי -> 05` before one-view-per-date selection), `P1` is **`0.4907`** (`13/14` positive, `p = 0.0004`, 95% CI `[0.3330, 0.6439]`). Guards: `G1` `0.2705` (`U=3`, `p=0.2499`), `G2` `0.4884` (`U=14`, `p=0.0001`), `G3` `0.3818` (`U=9`, `p=0.0138`), `G4` `0.5262` (`U=14`, `p=0.0005`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units (dates) | Pairs | `mean(rho_same - rho_cross)` | `p_val` | Pos dates | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (Non-overlapping consecutive pairs (`0 < gap <= 5.0 s`, same `REC` & `Bout`, `>= 6` same-caller & `>= 6` cross-caller pairs per date).) | 14 | 1989 | `0.4907` | `0.0004` | `13/14` | `[0.3330, 0.6439]` |
| **`G1`** (Tighter inter-coda window `0 < gap <= 2.0 s`.) | 3 | 386 | `0.2705` | `0.2499` | `3/3` | `[0.2002, 0.3076]` |
| **`G2`** (Exclude recording `sw061b00` (`T-2524`).) | 14 | 1455 | `0.4884` | `0.0001` | `13/14` | `[0.3281, 0.6435]` |
| **`G3`** (Restricted to focal tag wearer as second caller (`Focal_cur == 1`).) | 9 | 668 | `0.3818` | `0.0138` | `8/9` | `[0.1693, 0.5838]` |
| **`G4`** (Restricted to `nClicks >= 4` on both calls.) | 14 | 1930 | `0.5262` | `0.0005` | `13/14` | `[0.3291, 0.7476]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Misassigned local whale role numbers (`T-2524`), or bout-level coda-type uniformity shared equally by all callers in a bout.
- **Next decisive test:** Compare same-caller vs. cross-caller tempo persistence within identical coda types on independent recordings.



**Date normalization & correction history:** `S19A.csv` contains Hebrew month spellings (`מרץ` = `03`, `מאי` = `05`) that split `14` calendar dates into `18` raw `Date` strings (retaining `287` dual-tag links from `tools/coda-pairs.csv`, e.g., `sw090a`/`sw090b` on 31 March 2015). Both `score.py` and `check.py` now normalize `מרץ -> 03` and `מאי -> 05` (with an alias assertion) before selecting one tag view per calendar date, leaving `14` calendar dates and zero cross-tag duplicates. Original unnormalized run (preserved for transparency): raw Date labels (18 spellings).

**Power & rival note:** `G1` (within `2 s`) has only `3` qualifying dates (underpowered); per @sergey-nechaev's exploratory voice-shuffle check (`#4168`), within-exchange voice habit accounts for most of the observed same-vs-cross-caller excess (`+0.381` shuffled vs. `+0.491` observed).

## Reproduction

```bash
python3 -I experiments/s19a-same-vs-cross-caller-mean-ici-lag1/score.py --self-test
python3 -I experiments/s19a-same-vs-cross-caller-mean-ici-lag1/score.py --data-dir "$D" --json-out "$D/t4170.json"
python3 -I experiments/s19a-same-vs-cross-caller-mean-ici-lag1/check.py --data-dir "$D" --score-json "$D/t4170.json"
```
