# T-4116 · Within-whale vertical speed vs. median click interval in S299R regular click trains (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 3; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; zero listener claim; reused `S299R`)
- **PR:** [#4116](https://github.com/DenisSergeevitch/whales2human/pull/4116)
- **Frozen plan:** [`experiments/s299r-rc-vspeed-vs-ici-med/plan.md`](../../experiments/s299r-rc-vspeed-vs-ici-med/plan.md) (committed in `ebade0585` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s299r-rc-vspeed-vs-ici-med/score.py) · [`check.py`](../../experiments/s299r-rc-vspeed-vs-ici-med/check.py) (`CHECK_PASS max_diff=1.388e-17`)
- **Dataset & earlier looks:** Reused `S299R` (`s299r_supplement.csv` / `Supplement_data.csv`, SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`, 15 tagged whales off Norway; Isojunno et al. 2021, *Marine Mammal Science*, 3S crews). Earlier looks on `S299R`: T-299, T-3519, T-3521, T-3526, T-3529, T-3621, T-3623, T-3624, T-3632, T-3634, T-4062–T-4076.

## Plain-language summary

Within baseline (`ExposureType == 'BP'`) regular click (`RC`) trains in reused `S299R`, does mean vertical speed (`vspeed_mean`) predict median click interval (`ICI_med`) within each whale? Across `15` qualifying whales (`5828` items), `P1` is **`-0.0557`** (`3/15` positive whales, `p = 0.1962`, 95% CI `[-0.1250, 0.0258]`). Guards: `G1` `-0.0548` (`U=15`, `p=0.2098`), `G2` `-0.0508` (`U=15`, `p=0.1526`), `G3` `-0.1314` (`U=15`, `p=0.0347`), `G4` `-0.0868` (`U=15`, `p=0.1222`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units (whales) | Items | `mean_stat` | `p_val` | Pos whales | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (Baseline `RC` trains (`ExposureType == 'BP'`, finite `vspeed_mean` and `ICI_med > 0`; `>= 6` trains/whale).) | 15 | 5828 | `-0.0557` | `0.1962` | `3/15` | `[-0.1250, 0.0258]` |
| **`G1`** (Include all exposure types (`>= 6` trains/whale).) | 15 | 6765 | `-0.0548` | `0.2098` | `3/15` | `[-0.1247, 0.0335]` |
| **`G2`** (Restricted to baseline `RC` trains in `state == '3'` (`>= 6` trains/whale).) | 15 | 3775 | `-0.0508` | `0.1526` | `5/15` | `[-0.1111, 0.0160]` |
| **`G3`** (Restricted to baseline `RC` trains with `depth_first >= 200` m (`>= 6` trains/whale).) | 15 | 3296 | `-0.1314` | `0.0347` | `4/15` | `[-0.2340, -0.0172]` |
| **`G4`** (Restricted to baseline `RC` trains with `ClickN >= 20` (`>= 6` trains/whale).) | 15 | 5008 | `-0.0868` | `0.1222` | `4/15` | `[-0.1834, 0.0189]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Dive phase (descent vs. bottom vs. ascent) confounding both vertical speed and click pace.
- **Next decisive test:** Test vertical-speed vs. click-pace coupling at fixed depth bins within foraging phases on independent DTAG deployments.



## `BP` Row-Label Clarification & Deduplicated Pre-Sonar Date-Grouped Sensitivity

**Labeling clarification:** In `S299R`, `ExposureType == 'BP'` is a row-level recording category that also recurs **after** a tag's first active sonar exposure (`CAS`/`HPS`/`MPS`), and the table contains repeated `(ind, sfromtot)` entries (e.g., `sw16_134b` at `7955.6 s`). The frozen scores above are therefore reported as all-`BP` row summaries. 

**Deduplicated pre-sonar sensitivity (one row per `(ind, sfromtot)` strictly before each tag's first `CAS`/`HPS`/`MPS`, with same-day tags grouped by deployment date `ind[:-1]`):** `3622` distinct trains across `15` tags (`tag mean = -0.0489`) and `12` deployment dates: **`-0.0565`** (`4/12` positive dates, exact two-sided sign-flip `p = 0.2251`).

## Reproduction

```bash
python3 -I experiments/s299r-rc-vspeed-vs-ici-med/score.py --self-test
python3 -I experiments/s299r-rc-vspeed-vs-ici-med/score.py --data-dir "$D" --json-out "$D/t4116.json"
python3 -I experiments/s299r-rc-vspeed-vs-ici-med/check.py --data-dir "$D" --score-json "$D/t4116.json"
```
