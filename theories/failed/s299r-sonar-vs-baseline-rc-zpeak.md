# T-4154 · Within-whale sonar exposure vs. baseline peak click level (zpeak0) in S299R (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 3; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; zero listener claim; reused `S299R`)
- **PR:** [#4154](https://github.com/DenisSergeevitch/whales2human/pull/4154)
- **Frozen plan:** [`experiments/s299r-sonar-vs-baseline-rc-zpeak/plan.md`](../../experiments/s299r-sonar-vs-baseline-rc-zpeak/plan.md) (committed in `9f5e6c45a` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s299r-sonar-vs-baseline-rc-zpeak/score.py) · [`check.py`](../../experiments/s299r-sonar-vs-baseline-rc-zpeak/check.py) (`CHECK_PASS max_diff=0.000e+00`)
- **Dataset & earlier looks:** Reused `S299R` (`Supplement_data.csv`, SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`, 15 tagged whales off Norway; Isojunno et al. 2021, *Marine Mammal Science*, 3S crews). Earlier looks: T-299, T-3519–T-3634, T-4062–T-4076, T-4115–T-4119, T-4137–T-4141.

## Plain-language summary

Within each tagged whale in reused `S299R`, does regular-click peak level (`zpeak0`) differ between exposure (`ExposureType != 'BP'`) and baseline (`ExposureType == 'BP'`) (`median_zpeak_exp - median_zpeak_base`)? Across `14` qualifying whales (`6869` trains), `P1` is **`0.3348`** (`9/14` positive whales, `p = 0.4500`, 95% CI `[-0.4751, 1.1379]`). Guards: `G1` `-0.0713` (`U=14`, `p=0.8996`), `G2` `1.5315` (`U=13`, `p=0.1585`), `G3` `0.1516` (`U=14`, `p=0.5997`), `G4` `0.3597` (`U=13`, `p=0.5013`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units (whales) | Trains | `mean_stat` | `p_val` | Pos whales | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All `RC` trains (`ExposureType != 'BP'` vs. `'BP'`, `>= 3` per group per whale).) | 14 | 6869 | `0.3348` | `0.4500` | `9/14` | `[-0.4751, 1.1379]` |
| **`G1`** (Restricted to foraging state `state == '3'` (`>= 3` per group per whale).) | 14 | 4475 | `-0.0713` | `0.8996` | `6/14` | `[-1.1177, 0.9070]` |
| **`G2`** (Restricted to deep trains `depth_first >= 200` m (`>= 3` per group per whale).) | 13 | 3484 | `1.5315` | `0.1585` | `9/13` | `[-0.2741, 3.5534]` |
| **`G3`** (Restricted to `ClickN >= 20` (`>= 3` per group per whale).) | 14 | 5740 | `0.1516` | `0.5997` | `6/14` | `[-0.2704, 0.6824]` |
| **`G4`** (Active sonar only (`ExposureType in {'CAS', 'MPS', 'HPS'}` vs. `'BP'`, excluding `'NS'` no-sonar control; `>= 3` per group per whale).) | 13 | 6308 | `0.3597` | `0.5013` | `7/13` | `[-0.5882, 1.3610]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Tag drift/slippage over deployment time (exposure typically follows baseline) or depth differences.
- **Next decisive test:** Control for tag-attachment elapsed time and depth when comparing exposure vs. baseline click levels.



## `BP` Row-Label Clarification & Deduplicated Pre-Sonar Date-Grouped Sensitivity

**Labeling clarification:** In the frozen analysis above, `P1` compares **`non-BP` vs. `BP` rows** (where `non-BP` includes no-sonar `NS` controls and `BP` is a source recording category that also recurs after active sonar `CAS`/`HPS`/`MPS`); active sonar (`CAS`/`HPS`/`MPS`) is specifically isolated in `G4`. Furthermore, `S299R` contains repeated `(ind, sfromtot)` rows, so frozen counts represent recording rows rather than distinct starts.

**Sensitivities (retaining frozen scores above):**
- **Distinct starts (`P1`, deduplicated on `(ind, sfromtot)`):** `6843` distinct starts across `14` tags, mean `0.3253` (date-grouped `12` dates: `0.4318`, exact `p = 0.3291`).
- **Active sonar (`CAS`/`HPS`/`MPS`) vs. pre-sonar `BP` only (`G4`, deduplicated on `(ind, sfromtot)`):** `4034` distinct starts across `13` tags (`1.3162`), and averaged within `11` deployment dates (`ind[:-1]`): **`1.6046`** (`6/11` positive dates, exact two-sided sign-flip `p = 0.2256`).

## Reproduction

```bash
python3 -I experiments/s299r-sonar-vs-baseline-rc-zpeak/score.py --self-test
python3 -I experiments/s299r-sonar-vs-baseline-rc-zpeak/score.py --data-dir "$D" --json-out "$D/t4154.json"
python3 -I experiments/s299r-sonar-vs-baseline-rc-zpeak/check.py --data-dir "$D" --score-json "$D/t4154.json"
```
