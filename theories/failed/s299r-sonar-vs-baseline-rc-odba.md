# T-4155 · Within-whale sonar exposure vs. baseline body acceleration (odba_rms) in S299R (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 3; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; zero listener claim; reused `S299R`)
- **PR:** [#4155](https://github.com/DenisSergeevitch/whales2human/pull/4155)
- **Frozen plan:** [`experiments/s299r-sonar-vs-baseline-rc-odba/plan.md`](../../experiments/s299r-sonar-vs-baseline-rc-odba/plan.md) (committed in `805c22683` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s299r-sonar-vs-baseline-rc-odba/score.py) · [`check.py`](../../experiments/s299r-sonar-vs-baseline-rc-odba/check.py) (`CHECK_PASS max_diff=6.939e-18`)
- **Dataset & earlier looks:** Reused `S299R` (`Supplement_data.csv`, SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`, 15 tagged whales off Norway; Isojunno et al. 2021, *Marine Mammal Science*, 3S crews). Earlier looks: T-299, T-3519–T-3634, T-4062–T-4076, T-4115–T-4119, T-4137–T-4141.

## Plain-language summary

Within each tagged whale in reused `S299R`, does regular-click body acceleration (`odba_rms`) differ between exposure (`ExposureType != 'BP'`) and baseline (`ExposureType == 'BP'`) (`ln(median_odba_exp / median_odba_base)`)? Across `14` qualifying whales (`6877` trains), `P1` is **`-0.0577`** (`3/14` positive whales, `p = 0.0205`, 95% CI `[-0.0997, -0.0178]`). Guards: `G1` `-0.0496` (`U=14`, `p=0.0638`), `G2` `-0.1351` (`U=13`, `p=0.0492`), `G3` `-0.0358` (`U=14`, `p=0.0697`), `G4` `-0.0542` (`U=13`, `p=0.0429`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units (whales) | Trains | `mean_stat` | `p_val` | Pos whales | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All `RC` trains (`ExposureType != 'BP'` vs. `'BP'`, `>= 3` per group per whale).) | 14 | 6877 | `-0.0577` | `0.0205` | `3/14` | `[-0.0997, -0.0178]` |
| **`G1`** (Restricted to foraging state `state == '3'` (`>= 3` per group per whale).) | 14 | 4442 | `-0.0496` | `0.0638` | `5/14` | `[-0.0946, -0.0044]` |
| **`G2`** (Restricted to deep trains `depth_first >= 200` m (`>= 3` per group per whale).) | 13 | 3598 | `-0.1351` | `0.0492` | `4/13` | `[-0.2707, -0.0249]` |
| **`G3`** (Restricted to `ClickN >= 20` (`>= 3` per group per whale).) | 14 | 5735 | `-0.0358` | `0.0697` | `4/14` | `[-0.0692, -0.0029]` |
| **`G4`** (Active sonar only (`ExposureType in {'CAS', 'MPS', 'HPS'}` vs. `'BP'`, excluding `'NS'` no-sonar control; `>= 3` per group per whale).) | 13 | 6297 | `-0.0542` | `0.0429` | `3/13` | `[-0.0997, -0.0095]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Dive-phase composition or behavioral state shifts between baseline and exposure windows.
- **Next decisive test:** Test exposure vs. baseline ODBA within matched dive phases and vessel-approach distances.



## `BP` Row-Label Clarification & Deduplicated Pre-Sonar Date-Grouped Sensitivity

**Labeling clarification:** In the frozen analysis above, `P1` compares **`non-BP` vs. `BP` rows** (where `non-BP` includes no-sonar `NS` controls and `BP` is a source recording category that also recurs after active sonar `CAS`/`HPS`/`MPS`); active sonar (`CAS`/`HPS`/`MPS`) is specifically isolated in `G4`. Furthermore, `S299R` contains repeated `(ind, sfromtot)` rows, so frozen counts represent recording rows rather than distinct starts.

**Sensitivities (retaining frozen scores above):**
- **Distinct starts (`P1`, deduplicated on `(ind, sfromtot)`):** `6852` distinct starts across `14` tags, mean `-0.0601` (date-grouped `12` dates: `-0.0546`, exact `p = 0.0405`).
- **Active sonar (`CAS`/`HPS`/`MPS`) vs. pre-sonar `BP` only (`G4`, deduplicated on `(ind, sfromtot)`):** `4035` distinct starts across `13` tags (`-0.0832`), and averaged within `11` deployment dates (`ind[:-1]`): **`-0.0867`** (`2/11` positive dates, exact two-sided sign-flip `p = 0.0430`).

## Reproduction

```bash
python3 -I experiments/s299r-sonar-vs-baseline-rc-odba/score.py --self-test
python3 -I experiments/s299r-sonar-vs-baseline-rc-odba/score.py --data-dir "$D" --json-out "$D/t4155.json"
python3 -I experiments/s299r-sonar-vs-baseline-rc-odba/check.py --data-dir "$D" --score-json "$D/t4155.json"
```
