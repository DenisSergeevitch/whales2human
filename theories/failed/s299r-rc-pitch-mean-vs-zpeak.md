# T-4175 · Within-whale body pitch (pitch_mean) vs. peak click level (zpeak0) in S299R (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 3; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; zero listener claim; reused `S299R`)
- **PR:** [#4175](https://github.com/DenisSergeevitch/whales2human/pull/4175)
- **Frozen plan:** [`experiments/s299r-rc-pitch-mean-vs-zpeak/plan.md`](../../experiments/s299r-rc-pitch-mean-vs-zpeak/plan.md) (committed in `a7091b56b` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s299r-rc-pitch-mean-vs-zpeak/score.py) · [`check.py`](../../experiments/s299r-rc-pitch-mean-vs-zpeak/check.py) (`CHECK_PASS max_diff=1.388e-17`)
- **Dataset & earlier looks:** Reused `S299R` (`Supplement_data.csv`, SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`, 15 tagged whales off Norway; Isojunno et al. 2021, *Marine Mammal Science*, 3S crews). Earlier looks: T-299, T-3519–T-3634, T-4062–T-4076, T-4115–T-4119, T-4137–T-4141, T-4153–T-4157.

## Plain-language summary

Within baseline (`ExposureType == 'BP'`) regular click (`RC`) trains in reused `S299R`, does mean body pitch (`pitch_mean`) predict peak click level (`zpeak0`) within each whale? Across `15` qualifying whales (`5828` trains), `P1` is **`0.0815`** (`11/15` positive whales, `p = 0.0172`, 95% CI `[0.0228, 0.1396]`). Guards: `G1` `0.0765` (`U=15`, `p=0.0289`), `G2` `0.0381` (`U=15`, `p=0.4454`), `G3` `0.1274` (`U=15`, `p=0.0184`), `G4` `0.0838` (`U=15`, `p=0.0308`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units (whales) | Trains | `mean_stat` | `p_val` | Pos whales | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (Baseline `RC` trains (`ExposureType == 'BP'`, finite predictor and outcome; `>= 6` trains/whale).) | 15 | 5828 | `0.0815` | `0.0172` | `11/15` | `[0.0228, 0.1396]` |
| **`G1`** (Include all exposure types (`>= 6` trains/whale).) | 15 | 6765 | `0.0765` | `0.0289` | `13/15` | `[0.0190, 0.1316]` |
| **`G2`** (Restricted to baseline `RC` trains in foraging state `state == '3'` (`>= 6` trains/whale).) | 15 | 3775 | `0.0381` | `0.4454` | `9/15` | `[-0.0514, 0.1307]` |
| **`G3`** (Restricted to baseline deep `RC` trains with `depth_first >= 200` m (`>= 6` trains/whale).) | 15 | 3296 | `0.1274` | `0.0184` | `12/15` | `[0.0374, 0.2193]` |
| **`G4`** (Restricted to baseline `RC` trains with `ClickN >= 20` (`>= 6` trains/whale).) | 15 | 5008 | `0.0838` | `0.0308` | `12/15` | `[0.0164, 0.1525]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Dive depth or tag-body acoustic coupling varying with dive phase and posture.
- **Next decisive test:** Test pitch vs. click source level using calibrated far-field hydrophone arrays independent of on-animal tag coupling.



## `BP` Row-Label Clarification & Deduplicated Pre-Sonar Date-Grouped Sensitivity

**Labeling clarification:** In `S299R`, `ExposureType == 'BP'` is a row-level recording category that also recurs **after** a tag's first active sonar exposure (`CAS`/`HPS`/`MPS`), and the table contains repeated `(ind, sfromtot)` entries (e.g., `sw16_134b` at `7955.6 s`). The frozen scores above are therefore reported as all-`BP` row summaries.

**Deduplicated pre-sonar sensitivity (one row per `(ind, sfromtot)` strictly before each tag's first `CAS`/`HPS`/`MPS`, with same-day tags grouped by deployment date `ind[:-1]`):** `3622` distinct trains across `15` tags (`tag mean = 0.0515`) and `12` deployment dates: **`0.0481`** (`8/12` positive dates, exact two-sided sign-flip `p = 0.1641`).

## Reproduction

```bash
python3 -I experiments/s299r-rc-pitch-mean-vs-zpeak/score.py --self-test
python3 -I experiments/s299r-rc-pitch-mean-vs-zpeak/score.py --data-dir "$D" --json-out "$D/t4175.json"
python3 -I experiments/s299r-rc-pitch-mean-vs-zpeak/check.py --data-dir "$D" --score-json "$D/t4175.json"
```
