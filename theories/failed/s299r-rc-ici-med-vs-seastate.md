# T-4137 · Within-whale sea state vs. median click interval in S299R regular click trains (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 3; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; zero listener claim; reused `S299R`)
- **PR:** [#4137](https://github.com/DenisSergeevitch/whales2human/pull/4137)
- **Frozen plan:** [`experiments/s299r-rc-ici-med-vs-seastate/plan.md`](../../experiments/s299r-rc-ici-med-vs-seastate/plan.md) (committed in `c3686c5b2` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s299r-rc-ici-med-vs-seastate/score.py) · [`check.py`](../../experiments/s299r-rc-ici-med-vs-seastate/check.py) (`CHECK_PASS max_diff=6.939e-18`)
- **Dataset & earlier looks:** Reused `S299R` (`s299r_supplement.csv` / `Supplement_data.csv`, SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`, 15 tagged whales off Norway; Isojunno et al. 2021, *Marine Mammal Science*, 3S crews). Earlier looks: T-299, T-3519–T-3634, T-4062–T-4076, T-4115–T-4119.

## Plain-language summary

Within baseline (`ExposureType == 'BP'`) regular click (`RC`) trains with finite `SeaState` in reused `S299R`, does `SeaState` predict `ICI_med` within each whale? Across `14` qualifying whales (`4094` items), `P1` is **`-0.0266`** (`6/14` positive whales, `p = 0.5737`, 95% CI `[-0.1147, 0.0577]`). Guards: `G1` `-0.0217` (`U=14`, `p=0.6406`), `G2` `-0.0486` (`U=14`, `p=0.4035`), `G3` `-0.0423` (`U=14`, `p=0.4041`), `G4` `-0.0567` (`U=14`, `p=0.3835`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units (whales) | Items | `mean_stat` | `p_val` | Pos whales | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (Baseline `RC` trains (`ExposureType == 'BP'`, finite `SeaState` and `ICI_med > 0`; `>= 6` trains/whale).) | 14 | 4094 | `-0.0266` | `0.5737` | `6/14` | `[-0.1147, 0.0577]` |
| **`G1`** (Include all exposure types (`>= 6` trains/whale).) | 14 | 4799 | `-0.0217` | `0.6406` | `7/14` | `[-0.1083, 0.0607]` |
| **`G2`** (Restricted to baseline `RC` trains in `state == '3'` (`>= 6` trains/whale).) | 14 | 2615 | `-0.0486` | `0.4035` | `7/14` | `[-0.1514, 0.0536]` |
| **`G3`** (Restricted to baseline `RC` trains with `depth_first >= 200` m (`>= 6` trains/whale).) | 14 | 2188 | `-0.0423` | `0.4041` | `6/14` | `[-0.1372, 0.0440]` |
| **`G4`** (Restricted to baseline `RC` trains with `ClickN >= 20` (`>= 6` trains/whale).) | 14 | 3377 | `-0.0567` | `0.3835` | `6/14` | `[-0.1751, 0.0537]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Coarse hourly/bout-level `SeaState` variation coinciding with dive-depth or time-of-day shifts.
- **Next decisive test:** Test sea-state effects on click pace using continuous wave-buoy measurements across multi-day deployments.



## `BP` Row-Label Clarification & Deduplicated Pre-Sonar Date-Grouped Sensitivity

**Labeling clarification:** In `S299R`, `ExposureType == 'BP'` is a row-level recording category that also recurs **after** a tag's first active sonar exposure (`CAS`/`HPS`/`MPS`), and the table contains repeated `(ind, sfromtot)` entries (e.g., `sw16_134b` at `7955.6 s`). The frozen scores above are therefore reported as all-`BP` row summaries. 

**Deduplicated pre-sonar sensitivity (one row per `(ind, sfromtot)` strictly before each tag's first `CAS`/`HPS`/`MPS`, with same-day tags grouped by deployment date `ind[:-1]`):** `2597` distinct trains across `14` tags (`tag mean = 0.0814`) and `12` deployment dates: **`0.0676`** (`7/12` positive dates, exact two-sided sign-flip `p = 0.2441`).

## Reproduction

```bash
python3 -I experiments/s299r-rc-ici-med-vs-seastate/score.py --self-test
python3 -I experiments/s299r-rc-ici-med-vs-seastate/score.py --data-dir "$D" --json-out "$D/t4137.json"
python3 -I experiments/s299r-rc-ici-med-vs-seastate/check.py --data-dir "$D" --score-json "$D/t4137.json"
```
