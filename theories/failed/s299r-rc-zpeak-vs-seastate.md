# T-4138 · Within-whale sea state vs. peak click level (zpeak0) in S299R regular click trains (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 3; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; zero listener claim; reused `S299R`)
- **PR:** [#4138](https://github.com/DenisSergeevitch/whales2human/pull/4138)
- **Frozen plan:** [`experiments/s299r-rc-zpeak-vs-seastate/plan.md`](../../experiments/s299r-rc-zpeak-vs-seastate/plan.md) (committed in `a9b32bd77` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s299r-rc-zpeak-vs-seastate/score.py) · [`check.py`](../../experiments/s299r-rc-zpeak-vs-seastate/check.py) (`CHECK_PASS max_diff=1.388e-17`)
- **Dataset & earlier looks:** Reused `S299R` (`s299r_supplement.csv` / `Supplement_data.csv`, SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`, 15 tagged whales off Norway; Isojunno et al. 2021, *Marine Mammal Science*, 3S crews). Earlier looks: T-299, T-3519–T-3634, T-4062–T-4076, T-4115–T-4119.

## Plain-language summary

Within baseline (`ExposureType == 'BP'`) regular click (`RC`) trains with finite `SeaState` in reused `S299R`, does `SeaState` predict peak click level (`zpeak0`) within each whale? Across `14` qualifying whales (`4094` items), `P1` is **`-0.0677`** (`5/14` positive whales, `p = 0.1203`, 95% CI `[-0.1475, 0.0058]`). Guards: `G1` `-0.0701` (`U=14`, `p=0.1047`), `G2` `-0.0690` (`U=14`, `p=0.1006`), `G3` `-0.1127` (`U=14`, `p=0.0502`), `G4` `-0.0786` (`U=14`, `p=0.0731`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units (whales) | Items | `mean_stat` | `p_val` | Pos whales | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (Baseline `RC` trains (`ExposureType == 'BP'`, finite `SeaState` and `zpeak0`; `>= 6` trains/whale).) | 14 | 4094 | `-0.0677` | `0.1203` | `5/14` | `[-0.1475, 0.0058]` |
| **`G1`** (Include all exposure types (`>= 6` trains/whale).) | 14 | 4799 | `-0.0701` | `0.1047` | `5/14` | `[-0.1464, -0.0033]` |
| **`G2`** (Restricted to baseline `RC` trains in `state == '3'` (`>= 6` trains/whale).) | 14 | 2615 | `-0.0690` | `0.1006` | `4/14` | `[-0.1436, 0.0038]` |
| **`G3`** (Restricted to baseline `RC` trains with `depth_first >= 200` m (`>= 6` trains/whale).) | 14 | 2188 | `-0.1127` | `0.0502` | `3/14` | `[-0.2209, -0.0158]` |
| **`G4`** (Restricted to baseline `RC` trains with `ClickN >= 20` (`>= 6` trains/whale).) | 14 | 3377 | `-0.0786` | `0.0731` | `5/14` | `[-0.1632, -0.0059]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Coarse `SeaState` steps coinciding with tag slippage or depth changes.
- **Next decisive test:** Test Lombard-like click amplitude adjustment against independent silent-pause ambient noise measurements.



## `BP` Row-Label Clarification & Deduplicated Pre-Sonar Date-Grouped Sensitivity

**Labeling clarification:** In `S299R`, `ExposureType == 'BP'` is a row-level recording category that also recurs **after** a tag's first active sonar exposure (`CAS`/`HPS`/`MPS`), and the table contains repeated `(ind, sfromtot)` entries (e.g., `sw16_134b` at `7955.6 s`). The frozen scores above are therefore reported as all-`BP` row summaries. 

**Deduplicated pre-sonar sensitivity (one row per `(ind, sfromtot)` strictly before each tag's first `CAS`/`HPS`/`MPS`, with same-day tags grouped by deployment date `ind[:-1]`):** `2597` distinct trains across `14` tags (`tag mean = -0.0393`) and `12` deployment dates: **`-0.0258`** (`6/12` positive dates, exact two-sided sign-flip `p = 0.3413`).

## Reproduction

```bash
python3 -I experiments/s299r-rc-zpeak-vs-seastate/score.py --self-test
python3 -I experiments/s299r-rc-zpeak-vs-seastate/score.py --data-dir "$D" --json-out "$D/t4138.json"
python3 -I experiments/s299r-rc-zpeak-vs-seastate/check.py --data-dir "$D" --score-json "$D/t4138.json"
```
