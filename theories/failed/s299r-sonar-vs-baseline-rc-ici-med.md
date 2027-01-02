# T-4153 · Within-whale sonar exposure vs. baseline regular-click pace (ICI_med) in S299R (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 3; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; zero listener claim; reused `S299R`)
- **PR:** [#4153](https://github.com/DenisSergeevitch/whales2human/pull/4153)
- **Frozen plan:** [`experiments/s299r-sonar-vs-baseline-rc-ici-med/plan.md`](../../experiments/s299r-sonar-vs-baseline-rc-ici-med/plan.md) (committed in `43c9345ee` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s299r-sonar-vs-baseline-rc-ici-med/score.py) · [`check.py`](../../experiments/s299r-sonar-vs-baseline-rc-ici-med/check.py) (`CHECK_PASS max_diff=0.000e+00`)
- **Dataset & earlier looks:** Reused `S299R` (`Supplement_data.csv`, SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`, 15 tagged whales off Norway; Isojunno et al. 2021, *Marine Mammal Science*, 3S crews). Earlier looks: T-299, T-3519–T-3634, T-4062–T-4076, T-4115–T-4119, T-4137–T-4141.

## Plain-language summary

Within each tagged whale in reused `S299R` having `>= 3` exposure (`ExposureType != 'BP'`) and `>= 3` baseline (`ExposureType == 'BP'`) regular-click (`RC`) trains, does `ln(median_ICImed_exp / median_ICImed_base)` differ systematically from zero? Across `14` qualifying whales (`6869` trains), `P1` is **`0.0292`** (`8/14` positive whales, `p = 0.4462`, 95% CI `[-0.0285, 0.0993]`). Guards: `G1` `0.0192` (`U=14`, `p=0.7363`), `G2` `0.1524` (`U=13`, `p=0.0610`), `G3` `0.0344` (`U=14`, `p=0.4221`), `G4` `-0.0056` (`U=13`, `p=0.8738`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units (whales) | Trains | `mean_stat` | `p_val` | Pos whales | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All `RC` trains (`ExposureType != 'BP'` vs. `'BP'`, `>= 3` per group per whale).) | 14 | 6869 | `0.0292` | `0.4462` | `8/14` | `[-0.0285, 0.0993]` |
| **`G1`** (Restricted to foraging state `state == '3'` (`>= 3` per group per whale).) | 14 | 4475 | `0.0192` | `0.7363` | `7/14` | `[-0.0518, 0.1055]` |
| **`G2`** (Restricted to deep trains `depth_first >= 200` m (`>= 3` per group per whale).) | 13 | 3484 | `0.1524` | `0.0610` | `10/13` | `[0.0243, 0.2926]` |
| **`G3`** (Restricted to `ClickN >= 20` (`>= 3` per group per whale).) | 14 | 5740 | `0.0344` | `0.4221` | `7/14` | `[-0.0270, 0.1102]` |
| **`G4`** (Active sonar only (`ExposureType in {'CAS', 'MPS', 'HPS'}` vs. `'BP'`, excluding `'NS'` no-sonar control; `>= 3` per group per whale).) | 13 | 6308 | `-0.0056` | `0.8738` | `6/13` | `[-0.0668, 0.0590]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Time-of-day or dive-depth differences between baseline and exposure periods (and `Isojunno et al. 2021` already reported null naval sonar effects on echolocation tactics).
- **Next decisive test:** Compare pre-exposure vs. exposure `RC` pace matched by dive depth and time of day on independent sonar-exposure deployments.



## `BP` Row-Label Clarification & Deduplicated Pre-Sonar Date-Grouped Sensitivity

**Labeling clarification:** In the frozen analysis above, `P1` compares **`non-BP` vs. `BP` rows** (where `non-BP` includes no-sonar `NS` controls and `BP` is a source recording category that also recurs after active sonar `CAS`/`HPS`/`MPS`); active sonar (`CAS`/`HPS`/`MPS`) is specifically isolated in `G4`. Furthermore, `S299R` contains repeated `(ind, sfromtot)` rows, so frozen counts represent recording rows rather than distinct starts.

**Sensitivities (retaining frozen scores above):**
- **Distinct starts (`P1`, deduplicated on `(ind, sfromtot)`):** `6843` distinct starts across `14` tags, mean `0.0299` (date-grouped `12` dates: `0.0418`, exact `p = 0.3140`).
- **Active sonar (`CAS`/`HPS`/`MPS`) vs. pre-sonar `BP` only (`G4`, deduplicated on `(ind, sfromtot)`):** `4034` distinct starts across `13` tags (`0.0170`), and averaged within `11` deployment dates (`ind[:-1]`): **`0.0316`** (`6/11` positive dates, exact two-sided sign-flip `p = 0.5840`).

## Reproduction

```bash
python3 -I experiments/s299r-sonar-vs-baseline-rc-ici-med/score.py --self-test
python3 -I experiments/s299r-sonar-vs-baseline-rc-ici-med/score.py --data-dir "$D" --json-out "$D/t4153.json"
python3 -I experiments/s299r-sonar-vs-baseline-rc-ici-med/check.py --data-dir "$D" --score-json "$D/t4153.json"
```
