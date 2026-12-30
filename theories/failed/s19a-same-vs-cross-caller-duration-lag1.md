# T-4168 · Same-caller vs. cross-caller lag-1 coda duration persistence in S19A (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 4; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; reused `S19A`)
- **PR:** [#4168](https://github.com/DenisSergeevitch/whales2human/pull/4168) (follows up `T-4158`)
- **Frozen plan:** [`experiments/s19a-same-vs-cross-caller-duration-lag1/plan.md`](../../experiments/s19a-same-vs-cross-caller-duration-lag1/plan.md) (committed in `413396f2a` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s19a-same-vs-cross-caller-duration-lag1/score.py) · [`check.py`](../../experiments/s19a-same-vs-cross-caller-duration-lag1/check.py) (`CHECK_PASS max_diff=5.551e-17`)
- **Dataset & earlier looks:** Reused `S19A` (`S19A.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`, one tag view per date across 14 calendar dates (normalized from 18 raw Date spellings) to avoid `T-3074` dual-tag duplicates). Earlier looks: T-1487, T-2524, T-3074, T-3388, T-4077, T-4078, T-4110–T-4114, T-4131–T-4135, T-4143–T-4147, T-4158–T-4162.

## Plain-language summary

Following up `T-4158`, does same-caller lag-1 Spearman persistence of coda duration (`Duration`) exceed cross-caller lag-1 persistence (`rho_same - rho_cross`) in one-view-per-date `S19A`? Across `14` qualifying calendar dates (`1989` items, after normalizing Hebrew month names `מרץ -> 03` and `מאי -> 05` before one-view-per-date selection), `P1` is **`0.3842`** (`13/14` positive, `p = 0.0014`, 95% CI `[0.2314, 0.5271]`). Guards: `G1` `0.0426` (`U=3`, `p=0.7460`), `G2` `0.3791` (`U=14`, `p=0.0009`), `G3` `0.3629` (`U=9`, `p=0.0173`), `G4` `0.3564` (`U=14`, `p=0.0047`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units (dates) | Pairs | `mean(rho_same - rho_cross)` | `p_val` | Pos dates | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (Non-overlapping consecutive pairs (`0 < gap <= 5.0 s`, same `REC` & `Bout`, `>= 6` same-caller & `>= 6` cross-caller pairs per date).) | 14 | 1989 | `0.3842` | `0.0014` | `13/14` | `[0.2314, 0.5271]` |
| **`G1`** (Tighter inter-coda window `0 < gap <= 2.0 s`.) | 3 | 386 | `0.0426` | `0.7460` | `2/3` | `[-0.1752, 0.1844]` |
| **`G2`** (Exclude recording `sw061b00` (`T-2524`).) | 14 | 1455 | `0.3791` | `0.0009` | `13/14` | `[0.2173, 0.5176]` |
| **`G3`** (Restricted to focal tag wearer as second caller (`Focal_cur == 1`).) | 9 | 668 | `0.3629` | `0.0173` | `8/9` | `[0.1490, 0.5478]` |
| **`G4`** (Restricted to `nClicks >= 4` on both calls.) | 14 | 1930 | `0.3564` | `0.0047` | `13/14` | `[0.1696, 0.5197]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Misassigned local whale role numbers (`T-2524`), or bout-level coda-type uniformity shared equally by all callers in a bout.
- **Next decisive test:** Decompose cross-caller duration correlation beyond bout-level tempo on independent paired-tag encounters.



**Date normalization & correction history:** `S19A.csv` contains Hebrew month spellings (`מרץ` = `03`, `מאי` = `05`) that split `14` calendar dates into `18` raw `Date` strings (retaining `287` dual-tag links from `tools/coda-pairs.csv`, e.g., `sw090a`/`sw090b` on 31 March 2015). Both `score.py` and `check.py` now normalize `מרץ -> 03` and `מאי -> 05` (with an alias assertion) before selecting one tag view per calendar date, leaving `14` calendar dates and zero cross-tag duplicates. Original unnormalized run (preserved for transparency): raw Date labels (18 spellings).

**Exploratory voice-habit rival & `G1` power (@sergey-nechaev):** `G1` (within `2 s`) has only `3` qualifying dates (minimum possible sign-flip `p = 0.25`), so `G1` is underpowered/undecided rather than evidence of no effect. Shuffling each voice's codas within its own exchange (`400` permutations, preserving caller turn order) accounts for most of the same-vs-cross-caller gap on duration (`+0.348` shuffled vs. `+0.384` observed, leaving `+0.036`, `p = 0.67`), mean gap (`+0.109`, `p = 0.22`), first gap (`+0.112`, `p = 0.18`), and last gap (`+0.055`, `p = 0.40`), while click count retains an order-dependent residual (`+0.357`, `p = 0.003`). See also merged [T-2984](../current/cross-ocean-coda-tempo-lag1-autocorr.md).



**Caller-label note:** The same-vs-cross-caller comparison uses local `Whale` labels in `S19A.csv` rather than independently verified caller identities.

## Reproduction

```bash
python3 -I experiments/s19a-same-vs-cross-caller-duration-lag1/score.py --self-test
python3 -I experiments/s19a-same-vs-cross-caller-duration-lag1/score.py --data-dir "$D" --json-out "$D/t4168.json"
python3 -I experiments/s19a-same-vs-cross-caller-duration-lag1/check.py --data-dir "$D" --score-json "$D/t4168.json"
```
