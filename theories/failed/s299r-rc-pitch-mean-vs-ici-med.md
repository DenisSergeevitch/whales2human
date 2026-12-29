# T-4174 · Within-whale body pitch (pitch_mean) vs. median click interval in S299R (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 3; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; zero listener claim; reused `S299R`)
- **PR:** [#4174](https://github.com/DenisSergeevitch/whales2human/pull/4174)
- **Frozen plan:** [`experiments/s299r-rc-pitch-mean-vs-ici-med/plan.md`](../../experiments/s299r-rc-pitch-mean-vs-ici-med/plan.md) (committed in `55cab5d41` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s299r-rc-pitch-mean-vs-ici-med/score.py) · [`check.py`](../../experiments/s299r-rc-pitch-mean-vs-ici-med/check.py) (`CHECK_PASS max_diff=2.776e-17`)
- **Dataset & earlier looks:** Reused `S299R` (`Supplement_data.csv`, SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`, 15 tagged whales off Norway; Isojunno et al. 2021, *Marine Mammal Science*, 3S crews). Earlier looks: T-299, T-3519–T-3634, T-4062–T-4076, T-4115–T-4119, T-4137–T-4141, T-4153–T-4157.

## Plain-language summary

Within baseline (`ExposureType == 'BP'`) regular click (`RC`) trains in reused `S299R`, does mean body pitch (`pitch_mean`) predict median click interval (`ICI_med`) within each whale? Across `15` qualifying whales (`5828` trains), `P1` is **`0.0460`** (`11/15` positive whales, `p = 0.3154`, 95% CI `[-0.0443, 0.1230]`). Guards: `G1` `0.0469` (`U=15`, `p=0.3111`), `G2` `0.0383` (`U=15`, `p=0.2344`), `G3` `0.1004` (`U=15`, `p=0.0724`), `G4` `0.0682` (`U=15`, `p=0.2210`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units (whales) | Trains | `mean_stat` | `p_val` | Pos whales | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (Baseline `RC` trains (`ExposureType == 'BP'`, finite predictor and outcome; `>= 6` trains/whale).) | 15 | 5828 | `0.0460` | `0.3154` | `11/15` | `[-0.0443, 0.1230]` |
| **`G1`** (Include all exposure types (`>= 6` trains/whale).) | 15 | 6765 | `0.0469` | `0.3111` | `11/15` | `[-0.0431, 0.1249]` |
| **`G2`** (Restricted to baseline `RC` trains in foraging state `state == '3'` (`>= 6` trains/whale).) | 15 | 3775 | `0.0383` | `0.2344` | `9/15` | `[-0.0210, 0.0961]` |
| **`G3`** (Restricted to baseline deep `RC` trains with `depth_first >= 200` m (`>= 6` trains/whale).) | 15 | 3296 | `0.1004` | `0.0724` | `11/15` | `[-0.0050, 0.1945]` |
| **`G4`** (Restricted to baseline `RC` trains with `ClickN >= 20` (`>= 6` trains/whale).) | 15 | 5008 | `0.0682` | `0.2210` | `10/15` | `[-0.0393, 0.1646]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Dive phase (steep downward pitch during descent vs. level bottom foraging) confounding pitch and click pace.
- **Next decisive test:** Test pitch vs. click pace strictly within depth-matched bottom-phase foraging on independent DTAG deployments.



## `BP` Row-Label Clarification & Deduplicated Pre-Sonar Date-Grouped Sensitivity

**Labeling clarification:** In `S299R`, `ExposureType == 'BP'` is a row-level recording category that also recurs **after** a tag's first active sonar exposure (`CAS`/`HPS`/`MPS`), and the table contains repeated `(ind, sfromtot)` entries (e.g., `sw16_134b` at `7955.6 s`). The frozen scores above are therefore reported as all-`BP` row summaries.

**Deduplicated pre-sonar sensitivity (one row per `(ind, sfromtot)` strictly before each tag's first `CAS`/`HPS`/`MPS`, with same-day tags grouped by deployment date `ind[:-1]`):** `3622` distinct trains across `15` tags (`tag mean = 0.0360`) and `12` deployment dates: **`0.0475`** (`7/12` positive dates, exact two-sided sign-flip `p = 0.3364`).

## Reproduction

```bash
python3 -I experiments/s299r-rc-pitch-mean-vs-ici-med/score.py --self-test
python3 -I experiments/s299r-rc-pitch-mean-vs-ici-med/score.py --data-dir "$D" --json-out "$D/t4174.json"
python3 -I experiments/s299r-rc-pitch-mean-vs-ici-med/check.py --data-dir "$D" --score-json "$D/t4174.json"
```
