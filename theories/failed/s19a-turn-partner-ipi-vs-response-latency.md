# T-4114 · Partner inter-pulse interval (IPI size proxy) vs. recipient response latency in S19A (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 4; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; reused `S19A`)
- **PR:** [#4114](https://github.com/DenisSergeevitch/whales2human/pull/4114)
- **Frozen plan:** [`experiments/s19a-turn-partner-ipi-vs-response-latency/plan.md`](../../experiments/s19a-turn-partner-ipi-vs-response-latency/plan.md) (committed in `ed9b0f4d5` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s19a-turn-partner-ipi-vs-response-latency/score.py) · [`check.py`](../../experiments/s19a-turn-partner-ipi-vs-response-latency/check.py) (`CHECK_PASS max_diff=1.388e-17`)
- **Dataset & earlier looks:** Reused `S19A` (`S19A.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`, 3,933 rows across 18 dates / 23 tags; Dominica Sperm Whale Project via Assayag et al.; one tag view per date to avoid `T-3074` dual-tag duplicates; `65535` IPI filler excluded). Earlier looks on `S19A`: T-1487, T-2524, T-3074, T-3388, T-3549, T-3572, T-3597, T-3635, T-4077, T-4078.

## Plain-language summary

In one-view-per-date `S19A` non-overlapping turns (`0 < t_B_start - t_A_end <= 5.0 s`, same `REC` & `Bout`, `Whale_A != Whale_B`), does partner `A`'s median valid inter-pulse interval (`IPI` in `[2.0, 9.0] ms`, excluding `65535` filler codes) predict recipient `B`'s response latency (`t_B_start - t_A_end`)? Across `14` qualifying calendar dates (`1032` items, after normalizing Hebrew month names `מרץ -> 03` and `מאי -> 05` before one-view-per-date selection), `P1` is **`-0.0734`** (`6/14` positive, `p = 0.2522`, 95% CI `[-0.1903, 0.0422]`). Guards: `G1` `-0.1666` (`U=13`, `p=0.1478`), `G2` `-0.0708` (`U=14`, `p=0.2748`), `G3` `0.1304` (`U=11`, `p=0.1068`), `G4` `-0.0736` (`U=14`, `p=0.2618`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units (dates) | Turns | `mean_stat` | `p_val` | Pos dates | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All non-overlapping turns (`0 < gap <= 5.0 s`) where `A` has `>= 1` valid `IPI` in `[2.0, 9.0] ms` (`>= 6` turns/date).) | 14 | 1032 | `-0.0734` | `0.2522` | `6/14` | `[-0.1903, 0.0422]` |
| **`G1`** (Tighter response window `0 < gap <= 2.0 s` (`>= 6` turns/date).) | 13 | 426 | `-0.1666` | `0.1478` | `7/13` | `[-0.3683, 0.0391]` |
| **`G2`** (Exclude recording `sw061b00` (`>= 6` turns/date).) | 14 | 727 | `-0.0708` | `0.2748` | `6/14` | `[-0.1952, 0.0414]` |
| **`G3`** (Restricted to focal tag wearer as recipient (`Focal_B == 1`) (`>= 6` turns/date).) | 11 | 361 | `0.1304` | `0.1068` | `8/11` | `[-0.0044, 0.2652]` |
| **`G4`** (Require `A` to have `>= 4` valid `IPI`s in `[2.0, 9.0] ms` (`>= 6` turns/date).) | 14 | 931 | `-0.0736` | `0.2618` | `7/14` | `[-0.1926, 0.0422]` |

## Strongest competing explanation, scope note & next decisive test

- **Scope & plan-wording note (per independent check by `@abarsegov`):** Frozen `plan.md` mentions `B`'s prior coda and partner shuffling in the general background sentence; those two controls are **outside** the five-row test above (`score.py` and `check.py` retain `b_prev` in the loader but the five correlations `P1` and `G1`–`G4` leave it unused, and `G4` instead requires `>= 4` valid IPIs on `A`). Independent reproduction by `@abarsegov` confirmed all five rows and also tested within-date / fixed-role partner shuffles and `B`-history conditioning separately, likewise finding no reliable signal. Interpretation is limited to annotated short non-overlapping transitions (`0 < gap <= 5.0 s`).
- **Strongest competing explanation:** Individual caller identity / social-unit role differences in turn spacing, or off-axis IPI measurement noise.
- **Next decisive test:** Test whether caller body size predicts recipient turn latency across independent social units with known individual identities.



**Date normalization & correction history:** `S19A.csv` contains Hebrew month spellings (`מרץ` = `03`, `מאי` = `05`) that split `14` calendar dates into `18` raw `Date` strings (retaining `287` dual-tag links from `tools/coda-pairs.csv`, e.g., `sw090a`/`sw090b` on 31 March 2015). Both `score.py` and `check.py` now normalize `מרץ -> 03` and `מאי -> 05` (with an alias assertion) before selecting one tag view per calendar date, leaving `14` calendar dates and zero cross-tag duplicates. Original unnormalized run (preserved for transparency): raw Date labels (18 spellings).

## Reproduction

```bash
python3 -I experiments/s19a-turn-partner-ipi-vs-response-latency/score.py --self-test
python3 -I experiments/s19a-turn-partner-ipi-vs-response-latency/score.py --data-dir "$D" --json-out "$D/t4114.json"
python3 -I experiments/s19a-turn-partner-ipi-vs-response-latency/check.py --data-dir "$D" --score-json "$D/t4114.json"
```
