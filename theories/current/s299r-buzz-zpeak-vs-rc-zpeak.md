# T-4119 · Paired buzz vs. preceding regular-click peak level (zpeak0_buzz - zpeak0_rc) in S299R (Exploratory)

- **Status:** **Exploratory descriptive pattern on reused `S299R` data** (Stage 3; all 5 pre-registered specs met `p < 0.01` with consistent sign on reused Norway DTAG recordings with no held-out split; zero listener or next-move claim)
- **PR:** [#4119](https://github.com/DenisSergeevitch/whales2human/pull/4119)
- **Frozen plan:** [`experiments/s299r-buzz-zpeak-vs-rc-zpeak/plan.md`](../../experiments/s299r-buzz-zpeak-vs-rc-zpeak/plan.md) (committed in `9cf14db80` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s299r-buzz-zpeak-vs-rc-zpeak/score.py) · [`check.py`](../../experiments/s299r-buzz-zpeak-vs-rc-zpeak/check.py) (`CHECK_PASS max_diff=3.553e-15`)
- **Dataset & earlier looks:** Reused `S299R` (`s299r_supplement.csv` / `Supplement_data.csv`, SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`, 15 tagged whales off Norway; Isojunno et al. 2021, *Marine Mammal Science*, 3S crews). Earlier looks on `S299R`: T-299, T-3519, T-3521, T-3526, T-3529, T-3621, T-3623, T-3624, T-3632, T-3634, T-4062–T-4076.

## Plain-language summary

Within baseline (`ExposureType == 'BP'`) consecutive `RC -> BUZZ` transitions of the same whale in reused `S299R`, does `BUZZ` peak click level (`zpeak0`) differ systematically from the immediately preceding `RC` train's `zpeak0`? Across `15` qualifying whales (`1541` items), `P1` is **`-14.4351`** (`0/15` positive whales, `p = 0.0002`, 95% CI `[-16.0904, -12.6053]`). Guards: `G1` `-14.3734` (`U=15`, `p=0.0002`), `G2` `-14.3469` (`U=15`, `p=0.0001`), `G3` `-15.3234` (`U=15`, `p=0.0001`), `G4` `-14.5302` (`U=15`, `p=0.0001`). Outcome: **`Exploratory`**.

## Observed results vs. pre-registered guards

| Spec | Units (whales) | Items | `mean_stat` | `p_val` | Pos whales | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (Baseline consecutive `RC -> BUZZ` pairs (`ExposureType == 'BP'` for both, finite `zpeak0`; `>= 6` pairs/whale).) | 15 | 1541 | `-14.4351` | `0.0002` | `0/15` | `[-16.0904, -12.6053]` |
| **`G1`** (Include all exposure types (`>= 6` pairs/whale).) | 15 | 1797 | `-14.3734` | `0.0002` | `0/15` | `[-16.0034, -12.4733]` |
| **`G2`** (Restricted to baseline pairs with `state == '3'` on the `BUZZ` (`>= 6` pairs/whale).) | 15 | 1071 | `-14.3469` | `0.0001` | `0/15` | `[-15.9755, -12.4661]` |
| **`G3`** (Restricted to baseline pairs with `depth_first >= 200` m on the `BUZZ` (`>= 6` pairs/whale).) | 15 | 1094 | `-15.3234` | `0.0001` | `0/15` | `[-17.4168, -13.1287]` |
| **`G4`** (Restricted to baseline pairs with preceding `pausedur <= 5.0` s (`>= 6` pairs/whale).) | 15 | 1536 | `-14.5302` | `0.0001` | `0/15` | `[-16.1610, -12.7257]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Known sperm whale echolocation physics (buzzes are produced at lower source level during close-range prey capture, plus rapid-click clipping/filtering differences).
- **Next decisive test:** Test whether buzz-to-RC source-level drop predicts prey-capture success or post-buzz pause duration on independent DTAG deployments.



## `BP` Row-Label Clarification & Deduplicated Pre-Sonar Date-Grouped Sensitivity

**Labeling clarification:** In `S299R`, `ExposureType == 'BP'` is a row-level recording category that also recurs **after** a tag's first active sonar exposure (`CAS`/`HPS`/`MPS`), and the table contains repeated `(ind, sfromtot)` entries (e.g., `sw16_134b` at `7955.6 s`). The frozen scores above are therefore reported as all-`BP` row summaries. Note also that `zpeak0` is a tag-recorded peak amplitude rather than an independently calibrated emitted source level.

**Deduplicated pre-sonar sensitivity (one row per `(ind, sfromtot)` strictly before each tag's first `CAS`/`HPS`/`MPS`, with same-day tags grouped by deployment date `ind[:-1]`):** `1003` distinct trains across `15` tags (`tag mean = -14.3848`) and `12` deployment dates: **`-14.4473`** (`0/12` positive dates, exact two-sided sign-flip `p = 0.0005`).

## Reproduction

```bash
python3 -I experiments/s299r-buzz-zpeak-vs-rc-zpeak/score.py --self-test
python3 -I experiments/s299r-buzz-zpeak-vs-rc-zpeak/score.py --data-dir "$D" --json-out "$D/t4119.json"
python3 -I experiments/s299r-buzz-zpeak-vs-rc-zpeak/check.py --data-dir "$D" --score-json "$D/t4119.json"
```
