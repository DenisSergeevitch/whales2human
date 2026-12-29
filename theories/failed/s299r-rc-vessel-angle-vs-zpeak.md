# T-4177 · Within-whale 3D whale-to-vessel angle (Angle) vs. peak click level (zpeak0) in S299R (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 3; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; zero listener claim; reused `S299R`)
- **PR:** [#4177](https://github.com/DenisSergeevitch/whales2human/pull/4177)
- **Frozen plan:** [`experiments/s299r-rc-vessel-angle-vs-zpeak/plan.md`](../../experiments/s299r-rc-vessel-angle-vs-zpeak/plan.md) (committed in `603394306` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s299r-rc-vessel-angle-vs-zpeak/score.py) · [`check.py`](../../experiments/s299r-rc-vessel-angle-vs-zpeak/check.py) (`CHECK_PASS max_diff=6.939e-18`)
- **Dataset & earlier looks:** Reused `S299R` (`Supplement_data.csv`, SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`, 15 tagged whales off Norway; Isojunno et al. 2021, *Marine Mammal Science*, 3S crews). Earlier looks: T-299, T-3519–T-3634, T-4062–T-4076, T-4115–T-4119, T-4137–T-4141, T-4153–T-4157.

## Plain-language summary

Within baseline (`ExposureType == 'BP'`) regular click (`RC`) trains in reused `S299R`, does 3D whale-to-vessel orientation angle (`Angle`) predict peak click level (`zpeak0`) within each whale? Across `15` qualifying whales (`5491` trains), `P1` is **`0.0097`** (`9/15` positive whales, `p = 0.7896`, 95% CI `[-0.0586, 0.0730]`). Guards: `G1` `0.0160` (`U=15`, `p=0.6560`), `G2` `0.0151` (`U=15`, `p=0.6443`), `G3` `-0.0255` (`U=15`, `p=0.6028`), `G4` `0.0204` (`U=15`, `p=0.5936`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units (whales) | Trains | `mean_stat` | `p_val` | Pos whales | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (Baseline `RC` trains (`ExposureType == 'BP'`, finite predictor and outcome; `>= 6` trains/whale).) | 15 | 5491 | `0.0097` | `0.7896` | `9/15` | `[-0.0586, 0.0730]` |
| **`G1`** (Include all exposure types (`>= 6` trains/whale).) | 15 | 6411 | `0.0160` | `0.6560` | `9/15` | `[-0.0518, 0.0773]` |
| **`G2`** (Restricted to baseline `RC` trains in foraging state `state == '3'` (`>= 6` trains/whale).) | 15 | 3565 | `0.0151` | `0.6443` | `9/15` | `[-0.0471, 0.0717]` |
| **`G3`** (Restricted to baseline deep `RC` trains with `depth_first >= 200` m (`>= 6` trains/whale).) | 15 | 3060 | `-0.0255` | `0.6028` | `8/15` | `[-0.1088, 0.0451]` |
| **`G4`** (Restricted to baseline `RC` trains with `ClickN >= 20` (`>= 6` trains/whale).) | 15 | 4718 | `0.0204` | `0.5936` | `10/15` | `[-0.0471, 0.0873]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** On-animal tag received level being insensitive to vessel angle, or dive-phase confounding.
- **Next decisive test:** Compare whale-to-vessel angle against far-field received click levels during controlled vessel approaches.



## `BP` Row-Label Clarification & Deduplicated Pre-Sonar Date-Grouped Sensitivity

**Labeling clarification:** In `S299R`, `ExposureType == 'BP'` is a row-level recording category that also recurs **after** a tag's first active sonar exposure (`CAS`/`HPS`/`MPS`), and the table contains repeated `(ind, sfromtot)` entries (e.g., `sw16_134b` at `7955.6 s`). The frozen scores above are therefore reported as all-`BP` row summaries.

**Deduplicated pre-sonar sensitivity (one row per `(ind, sfromtot)` strictly before each tag's first `CAS`/`HPS`/`MPS`, with same-day tags grouped by deployment date `ind[:-1]`):** `3353` distinct trains across `15` tags (`tag mean = 0.0503`) and `12` deployment dates: **`0.0393`** (`8/12` positive dates, exact two-sided sign-flip `p = 0.2314`).

## Reproduction

```bash
python3 -I experiments/s299r-rc-vessel-angle-vs-zpeak/score.py --self-test
python3 -I experiments/s299r-rc-vessel-angle-vs-zpeak/score.py --data-dir "$D" --json-out "$D/t4177.json"
python3 -I experiments/s299r-rc-vessel-angle-vs-zpeak/check.py --data-dir "$D" --score-json "$D/t4177.json"
```
