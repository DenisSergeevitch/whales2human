# T-4117 · Within-whale vertical speed vs. buzz duration in S299R foraging buzzes (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 3; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; zero listener claim; reused `S299R`)
- **PR:** [#4117](https://github.com/DenisSergeevitch/whales2human/pull/4117)
- **Frozen plan:** [`experiments/s299r-buzz-vspeed-vs-duration/plan.md`](../../experiments/s299r-buzz-vspeed-vs-duration/plan.md) (committed in `f61df016a` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s299r-buzz-vspeed-vs-duration/score.py) · [`check.py`](../../experiments/s299r-buzz-vspeed-vs-duration/check.py) (`CHECK_PASS max_diff=1.388e-17`)
- **Dataset & earlier looks:** Reused `S299R` (`s299r_supplement.csv` / `Supplement_data.csv`, SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`, 15 tagged whales off Norway; Isojunno et al. 2021, *Marine Mammal Science*, 3S crews). Earlier looks on `S299R`: T-299, T-3519, T-3521, T-3526, T-3529, T-3621, T-3623, T-3624, T-3632, T-3634, T-4062–T-4076.

## Plain-language summary

Within baseline (`ExposureType == 'BP'`) `BUZZ` trains in reused `S299R`, does mean vertical speed (`vspeed_mean`) predict buzz duration (`duration`) within each whale? Across `15` qualifying whales (`1655` items), `P1` is **`0.1406`** (`11/15` positive whales, `p = 0.0158`, 95% CI `[0.0444, 0.2327]`). Guards: `G1` `0.1444` (`U=15`, `p=0.0134`), `G2` `0.1162` (`U=15`, `p=0.0320`), `G3` `0.1557` (`U=15`, `p=0.0239`), `G4` `0.1491` (`U=15`, `p=0.0080`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units (whales) | Items | `mean_stat` | `p_val` | Pos whales | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (Baseline `BUZZ` trains (`ExposureType == 'BP'`, finite `vspeed_mean` and `duration > 0`; `>= 6` buzzes/whale).) | 15 | 1655 | `0.1406` | `0.0158` | `11/15` | `[0.0444, 0.2327]` |
| **`G1`** (Include all exposure types (`>= 6` buzzes/whale).) | 15 | 1923 | `0.1444` | `0.0134` | `11/15` | `[0.0537, 0.2376]` |
| **`G2`** (Restricted to baseline `BUZZ` trains in `state == '3'` (`>= 6` buzzes/whale).) | 15 | 1146 | `0.1162` | `0.0320` | `10/15` | `[0.0278, 0.2108]` |
| **`G3`** (Restricted to baseline `BUZZ` trains with `depth_first >= 200` m (`>= 6` buzzes/whale).) | 15 | 1199 | `0.1557` | `0.0239` | `11/15` | `[0.0436, 0.2676]` |
| **`G4`** (Restricted to baseline `BUZZ` trains with `ClickN >= 30` (`>= 6` buzzes/whale).) | 15 | 1542 | `0.1491` | `0.0080` | `11/15` | `[0.0573, 0.2395]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Prey depth layer or attack geometry (chase ascent/descent during prolonged prey pursuit).
- **Next decisive test:** Compare buzz duration against 3D tortuosity and prey-capture success on independent DTAG deployments.



## `BP` Row-Label Clarification & Deduplicated Pre-Sonar Date-Grouped Sensitivity

**Labeling clarification:** In `S299R`, `ExposureType == 'BP'` is a row-level recording category that also recurs **after** a tag's first active sonar exposure (`CAS`/`HPS`/`MPS`), and the table contains repeated `(ind, sfromtot)` entries (e.g., `sw16_134b` at `7955.6 s`). The frozen scores above are therefore reported as all-`BP` row summaries. 

**Deduplicated pre-sonar sensitivity (one row per `(ind, sfromtot)` strictly before each tag's first `CAS`/`HPS`/`MPS`, with same-day tags grouped by deployment date `ind[:-1]`):** `1074` distinct trains across `15` tags (`tag mean = 0.0600`) and `12` deployment dates: **`0.0721`** (`7/12` positive dates, exact two-sided sign-flip `p = 0.1919`).

## Reproduction

```bash
python3 -I experiments/s299r-buzz-vspeed-vs-duration/score.py --self-test
python3 -I experiments/s299r-buzz-vspeed-vs-duration/score.py --data-dir "$D" --json-out "$D/t4117.json"
python3 -I experiments/s299r-buzz-vspeed-vs-duration/check.py --data-dir "$D" --score-json "$D/t4117.json"
```
