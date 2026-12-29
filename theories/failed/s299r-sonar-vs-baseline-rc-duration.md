# T-4156 · Within-whale sonar exposure vs. baseline regular-click train duration in S299R (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 3; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; zero listener claim; reused `S299R`)
- **PR:** [#4156](https://github.com/DenisSergeevitch/whales2human/pull/4156)
- **Frozen plan:** [`experiments/s299r-sonar-vs-baseline-rc-duration/plan.md`](../../experiments/s299r-sonar-vs-baseline-rc-duration/plan.md) (committed in `05d26d2e5` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s299r-sonar-vs-baseline-rc-duration/score.py) · [`check.py`](../../experiments/s299r-sonar-vs-baseline-rc-duration/check.py) (`CHECK_PASS max_diff=5.551e-17`)
- **Dataset & earlier looks:** Reused `S299R` (`Supplement_data.csv`, SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`, 15 tagged whales off Norway; Isojunno et al. 2021, *Marine Mammal Science*, 3S crews). Earlier looks: T-299, T-3519–T-3634, T-4062–T-4076, T-4115–T-4119, T-4137–T-4141.

## Plain-language summary

Within each tagged whale in reused `S299R`, does regular-click train duration (`duration`) differ between exposure (`ExposureType != 'BP'`) and baseline (`ExposureType == 'BP'`) (`ln(median_dur_exp / median_dur_base)`)? Across `14` qualifying whales (`7287` trains), `P1` is **`0.0564`** (`9/14` positive whales, `p = 0.5891`, 95% CI `[-0.1463, 0.2368]`). Guards: `G1` `0.0320` (`U=14`, `p=0.8192`), `G2` `0.3581` (`U=13`, `p=0.0752`), `G3` `0.0765` (`U=14`, `p=0.2104`), `G4` `0.0220` (`U=13`, `p=0.8471`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units (whales) | Trains | `mean_stat` | `p_val` | Pos whales | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All `RC` trains (`ExposureType != 'BP'` vs. `'BP'`, `>= 3` per group per whale).) | 14 | 7287 | `0.0564` | `0.5891` | `9/14` | `[-0.1463, 0.2368]` |
| **`G1`** (Restricted to foraging state `state == '3'` (`>= 3` per group per whale).) | 14 | 4700 | `0.0320` | `0.8192` | `9/14` | `[-0.2218, 0.2664]` |
| **`G2`** (Restricted to deep trains `depth_first >= 200` m (`>= 3` per group per whale).) | 13 | 3598 | `0.3581` | `0.0752` | `7/13` | `[0.0155, 0.6922]` |
| **`G3`** (Restricted to `ClickN >= 20` (`>= 3` per group per whale).) | 14 | 5740 | `0.0765` | `0.2104` | `10/14` | `[-0.0185, 0.1982]` |
| **`G4`** (Active sonar only (`ExposureType in {'CAS', 'MPS', 'HPS'}` vs. `'BP'`, excluding `'NS'` no-sonar control; `>= 3` per group per whale).) | 13 | 6674 | `0.0220` | `0.8471` | `8/13` | `[-0.1856, 0.2100]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Prey-patch encounter rate or dive-depth differences between baseline and exposure periods.
- **Next decisive test:** Compare exposure vs. baseline click-train duration after matching dive depth and prey-buzz rate.



## `BP` Row-Label Clarification & Deduplicated Pre-Sonar Date-Grouped Sensitivity

**Labeling clarification:** In the frozen analysis above, `P1` compares **`non-BP` vs. `BP` rows** (where `non-BP` includes no-sonar `NS` controls and `BP` is a source recording category that also recurs after active sonar `CAS`/`HPS`/`MPS`); active sonar (`CAS`/`HPS`/`MPS`) is specifically isolated in `G4`. Furthermore, `S299R` contains repeated `(ind, sfromtot)` rows, so frozen counts represent recording rows rather than distinct starts.

**Sensitivities (retaining frozen scores above):**
- **Distinct starts (`P1`, deduplicated on `(ind, sfromtot)`):** `7258` distinct starts across `14` tags, mean `0.0646` (date-grouped `12` dates: `0.0910`, exact `p = 0.3628`).
- **Active sonar (`CAS`/`HPS`/`MPS`) vs. pre-sonar `BP` only (`G4`, deduplicated on `(ind, sfromtot)`):** `4277` distinct starts across `13` tags (`0.1361`), and averaged within `11` deployment dates (`ind[:-1]`): **`0.1684`** (`6/11` positive dates, exact two-sided sign-flip `p = 0.3076`).

## Reproduction

```bash
python3 -I experiments/s299r-sonar-vs-baseline-rc-duration/score.py --self-test
python3 -I experiments/s299r-sonar-vs-baseline-rc-duration/score.py --data-dir "$D" --json-out "$D/t4156.json"
python3 -I experiments/s299r-sonar-vs-baseline-rc-duration/check.py --data-dir "$D" --score-json "$D/t4156.json"
```
