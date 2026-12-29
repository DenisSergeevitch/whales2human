# T-4115 · Opening vs. median click interval ln(ICI_first / ICI_med) in S299R regular click trains (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 3; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; zero listener claim; reused `S299R`)
- **PR:** [#4115](https://github.com/DenisSergeevitch/whales2human/pull/4115)
- **Frozen plan:** [`experiments/s299r-rc-ici-first-vs-med-ratio/plan.md`](../../experiments/s299r-rc-ici-first-vs-med-ratio/plan.md) (committed in `6a7a358d1` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s299r-rc-ici-first-vs-med-ratio/score.py) · [`check.py`](../../experiments/s299r-rc-ici-first-vs-med-ratio/check.py) (`CHECK_PASS max_diff=2.776e-17`)
- **Dataset & earlier looks:** Reused `S299R` (`s299r_supplement.csv` / `Supplement_data.csv`, SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`, 15 tagged whales off Norway; Isojunno et al. 2021, *Marine Mammal Science*, 3S crews). Earlier looks on `S299R`: T-299, T-3519, T-3521, T-3526, T-3529, T-3621, T-3623, T-3624, T-3632, T-3634, T-4062–T-4076.

## Plain-language summary

Within baseline (`ExposureType == 'BP'`) regular click (`RC`) trains in reused `S299R`, does `ln(ICI_first / ICI_med)` differ systematically from zero across tagged individuals (`ind`)? Across `15` qualifying whales (`5995` items), `P1` is **`0.0719`** (`9/15` positive whales, `p = 0.1785`, 95% CI `[-0.0176, 0.1714]`). Guards: `G1` `0.0706` (`U=15`, `p=0.1860`), `G2` `0.0795` (`U=15`, `p=0.3046`), `G3` `0.1154` (`U=15`, `p=0.0682`), `G4` `0.0985` (`U=15`, `p=0.1225`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units (whales) | Items | `mean_stat` | `p_val` | Pos whales | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (Baseline `RC` trains (`ExposureType == 'BP'`, finite positive `ICI_first`, `ICI_med`; `>= 6` trains/whale).) | 15 | 5995 | `0.0719` | `0.1785` | `9/15` | `[-0.0176, 0.1714]` |
| **`G1`** (Include all exposure types (`RC` trains regardless of `ExposureType`; `>= 6` trains/whale).) | 15 | 6968 | `0.0706` | `0.1860` | `9/15` | `[-0.0196, 0.1696]` |
| **`G2`** (Restricted to baseline `RC` trains in foraging state `state == '3'` (`>= 6` trains/whale).) | 15 | 3885 | `0.0795` | `0.3046` | `10/15` | `[-0.0411, 0.2223]` |
| **`G3`** (Restricted to baseline deep `RC` trains with `depth_first >= 200` m (`>= 6` trains/whale).) | 15 | 3296 | `0.1154` | `0.0682` | `11/15` | `[-0.0003, 0.2280]` |
| **`G4`** (Restricted to baseline `RC` trains with `ClickN >= 20` (`>= 6` trains/whale).) | 15 | 5011 | `0.0985` | `0.1225` | `9/15` | `[-0.0079, 0.2181]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Train-start segmentation rule (first interval after a pause or buzz reflecting pause recovery or dive-phase onset rather than a stable train-internal pace ramp).
- **Next decisive test:** Test opening-to-median ICI ratio strictly within depth-matched bottom-phase `RC` trains after excluding post-buzz resumptions on new DTAG deployments.



## `BP` Row-Label Clarification & Deduplicated Pre-Sonar Date-Grouped Sensitivity

**Labeling clarification:** In `S299R`, `ExposureType == 'BP'` is a row-level recording category that also recurs **after** a tag's first active sonar exposure (`CAS`/`HPS`/`MPS`), and the table contains repeated `(ind, sfromtot)` entries (e.g., `sw16_134b` at `7955.6 s`). The frozen scores above are therefore reported as all-`BP` row summaries. 

**Deduplicated pre-sonar sensitivity (one row per `(ind, sfromtot)` strictly before each tag's first `CAS`/`HPS`/`MPS`, with same-day tags grouped by deployment date `ind[:-1]`):** `3722` distinct trains across `15` tags (`tag mean = 0.0941`) and `12` deployment dates: **`0.1058`** (`10/12` positive dates, exact two-sided sign-flip `p = 0.0347`).

## Reproduction

```bash
python3 -I experiments/s299r-rc-ici-first-vs-med-ratio/score.py --self-test
python3 -I experiments/s299r-rc-ici-first-vs-med-ratio/score.py --data-dir "$D" --json-out "$D/t4115.json"
python3 -I experiments/s299r-rc-ici-first-vs-med-ratio/check.py --data-dir "$D" --score-json "$D/t4115.json"
```
