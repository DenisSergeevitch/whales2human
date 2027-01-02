# T-4157 · Within-whale sonar exposure vs. baseline buzz duration in S299R (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 3; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; zero listener claim; reused `S299R`)
- **PR:** [#4157](https://github.com/DenisSergeevitch/whales2human/pull/4157)
- **Frozen plan:** [`experiments/s299r-sonar-vs-baseline-buzz-duration/plan.md`](../../experiments/s299r-sonar-vs-baseline-buzz-duration/plan.md) (committed in `67435bf3b` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s299r-sonar-vs-baseline-buzz-duration/score.py) · [`check.py`](../../experiments/s299r-sonar-vs-baseline-buzz-duration/check.py) (`CHECK_PASS max_diff=1.041e-17`)
- **Dataset & earlier looks:** Reused `S299R` (`Supplement_data.csv`, SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`, 15 tagged whales off Norway; Isojunno et al. 2021, *Marine Mammal Science*, 3S crews). Earlier looks: T-299, T-3519–T-3634, T-4062–T-4076, T-4115–T-4119, T-4137–T-4141.

## Plain-language summary

Within each tagged whale in reused `S299R`, does `BUZZ` train duration (`duration`) differ between exposure (`ExposureType != 'BP'`) and baseline (`ExposureType == 'BP'`) (`ln(median_dur_exp / median_dur_base)`)? Across `13` qualifying whales (`1861` trains), `P1` is **`-0.0465`** (`5/13` positive whales, `p = 0.4852`, 95% CI `[-0.1666, 0.0593]`). Guards: `G1` `-0.0244` (`U=13`, `p=0.7624`), `G2` `0.0362` (`U=11`, `p=0.7503`), `G3` `0.0373` (`U=13`, `p=0.5539`), `G4` `-0.0486` (`U=13`, `p=0.5988`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units (whales) | Trains | `mean_stat` | `p_val` | Pos whales | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All `BUZZ` trains (`ExposureType != 'BP'` vs. `'BP'`, `>= 3` per group per whale).) | 13 | 1861 | `-0.0465` | `0.4852` | `5/13` | `[-0.1666, 0.0593]` |
| **`G1`** (Restricted to foraging state `state == '3'` (`>= 3` per group per whale).) | 13 | 1303 | `-0.0244` | `0.7624` | `6/13` | `[-0.1853, 0.1130]` |
| **`G2`** (Restricted to deep trains `depth_first >= 200` m (`>= 3` per group per whale).) | 11 | 1280 | `0.0362` | `0.7503` | `6/11` | `[-0.1816, 0.2505]` |
| **`G3`** (Restricted to `ClickN >= 30` (`>= 3` per group per whale).) | 13 | 1710 | `0.0373` | `0.5539` | `6/13` | `[-0.0605, 0.1549]` |
| **`G4`** (Active sonar only (`ExposureType in {'CAS', 'MPS', 'HPS'}` vs. `'BP'`, excluding `'NS'` no-sonar control; `>= 3` per group per whale).) | 13 | 1803 | `-0.0486` | `0.5988` | `4/13` | `[-0.2037, 0.1350]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Small per-whale buzz counts during exposure or prey-depth differences.
- **Next decisive test:** Test buzz duration during active sonar exposure vs. matched silent-approach controls on independent deployments.



## `BP` Row-Label Clarification & Deduplicated Pre-Sonar Date-Grouped Sensitivity

**Labeling clarification:** In the frozen analysis above, `P1` compares **`non-BP` vs. `BP` rows** (where `non-BP` includes no-sonar `NS` controls and `BP` is a source recording category that also recurs after active sonar `CAS`/`HPS`/`MPS`); active sonar (`CAS`/`HPS`/`MPS`) is specifically isolated in `G4`. Furthermore, `S299R` contains repeated `(ind, sfromtot)` rows, so frozen counts represent recording rows rather than distinct starts.

**Sensitivities (retaining frozen scores above):**
- **Distinct starts (`P1`, deduplicated on `(ind, sfromtot)`):** `1857` distinct starts across `13` tags, mean `-0.0434` (date-grouped `11` dates: `-0.0149`, exact `p = 0.7832`).
- **Active sonar (`CAS`/`HPS`/`MPS`) vs. pre-sonar `BP` only (`G4`, deduplicated on `(ind, sfromtot)`):** `1221` distinct starts across `13` tags (`-0.0120`), and averaged within `11` deployment dates (`ind[:-1]`): **`0.0178`** (`3/11` positive dates, exact two-sided sign-flip `p = 0.8818`).

## Reproduction

```bash
python3 -I experiments/s299r-sonar-vs-baseline-buzz-duration/score.py --self-test
python3 -I experiments/s299r-sonar-vs-baseline-buzz-duration/score.py --data-dir "$D" --json-out "$D/t4157.json"
python3 -I experiments/s299r-sonar-vs-baseline-buzz-duration/check.py --data-dir "$D" --score-json "$D/t4157.json"
```
