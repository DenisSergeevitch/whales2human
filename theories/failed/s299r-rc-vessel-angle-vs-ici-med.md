# T-4176 · Within-whale 3D whale-to-vessel angle (Angle) vs. median click interval in S299R (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 3; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; zero listener claim; reused `S299R`)
- **PR:** [#4176](https://github.com/DenisSergeevitch/whales2human/pull/4176)
- **Frozen plan:** [`experiments/s299r-rc-vessel-angle-vs-ici-med/plan.md`](../../experiments/s299r-rc-vessel-angle-vs-ici-med/plan.md) (committed in `2b61dca8d` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s299r-rc-vessel-angle-vs-ici-med/score.py) · [`check.py`](../../experiments/s299r-rc-vessel-angle-vs-ici-med/check.py) (`CHECK_PASS max_diff=3.469e-18`)
- **Dataset & earlier looks:** Reused `S299R` (`Supplement_data.csv`, SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`, 15 tagged whales off Norway; Isojunno et al. 2021, *Marine Mammal Science*, 3S crews). Earlier looks: T-299, T-3519–T-3634, T-4062–T-4076, T-4115–T-4119, T-4137–T-4141, T-4153–T-4157.

## Plain-language summary

Within baseline (`ExposureType == 'BP'`) regular click (`RC`) trains in reused `S299R`, does 3D whale-to-vessel orientation angle (`Angle`) predict median click interval (`ICI_med`) within each whale? Across `15` qualifying whales (`5491` trains), `P1` is **`0.0221`** (`9/15` positive whales, `p = 0.5638`, 95% CI `[-0.0519, 0.0936]`). Guards: `G1` `0.0286` (`U=15`, `p=0.4252`), `G2` `0.0638` (`U=15`, `p=0.1840`), `G3` `-0.0098` (`U=15`, `p=0.8169`), `G4` `0.0132` (`U=15`, `p=0.7628`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units (whales) | Trains | `mean_stat` | `p_val` | Pos whales | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (Baseline `RC` trains (`ExposureType == 'BP'`, finite predictor and outcome; `>= 6` trains/whale).) | 15 | 5491 | `0.0221` | `0.5638` | `9/15` | `[-0.0519, 0.0936]` |
| **`G1`** (Include all exposure types (`>= 6` trains/whale).) | 15 | 6411 | `0.0286` | `0.4252` | `9/15` | `[-0.0388, 0.0928]` |
| **`G2`** (Restricted to baseline `RC` trains in foraging state `state == '3'` (`>= 6` trains/whale).) | 15 | 3565 | `0.0638` | `0.1840` | `9/15` | `[-0.0208, 0.1512]` |
| **`G3`** (Restricted to baseline deep `RC` trains with `depth_first >= 200` m (`>= 6` trains/whale).) | 15 | 3060 | `-0.0098` | `0.8169` | `8/15` | `[-0.0860, 0.0734]` |
| **`G4`** (Restricted to baseline `RC` trains with `ClickN >= 20` (`>= 6` trains/whale).) | 15 | 4718 | `0.0132` | `0.7628` | `8/15` | `[-0.0670, 0.0980]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Research vessel tracking geometry changing systematically across dive phases (descent/bottom/ascent).
- **Next decisive test:** Test whale-to-vessel orientation vs. click pace during controlled vessel passes at fixed dive depths.



## `BP` Row-Label Clarification & Deduplicated Pre-Sonar Date-Grouped Sensitivity

**Labeling clarification:** In `S299R`, `ExposureType == 'BP'` is a row-level recording category that also recurs **after** a tag's first active sonar exposure (`CAS`/`HPS`/`MPS`), and the table contains repeated `(ind, sfromtot)` entries (e.g., `sw16_134b` at `7955.6 s`). The frozen scores above are therefore reported as all-`BP` row summaries.

**Deduplicated pre-sonar sensitivity (one row per `(ind, sfromtot)` strictly before each tag's first `CAS`/`HPS`/`MPS`, with same-day tags grouped by deployment date `ind[:-1]`):** `3353` distinct trains across `15` tags (`tag mean = 0.0347`) and `12` deployment dates: **`0.0103`** (`6/12` positive dates, exact two-sided sign-flip `p = 0.8257`).

## Reproduction

```bash
python3 -I experiments/s299r-rc-vessel-angle-vs-ici-med/score.py --self-test
python3 -I experiments/s299r-rc-vessel-angle-vs-ici-med/score.py --data-dir "$D" --json-out "$D/t4176.json"
python3 -I experiments/s299r-rc-vessel-angle-vs-ici-med/check.py --data-dir "$D" --score-json "$D/t4176.json"
```
