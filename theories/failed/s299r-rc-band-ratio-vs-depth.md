# T-4118 · Within-whale depth vs. acoustic band-RMS difference (rms2_25 - rms1_25) in S299R (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 3; failed pre-registered `p < 0.01` & `U >= 6` same-sign gate across `P1` and `G1`–`G4`; zero listener claim; reused `S299R`)
- **PR:** [#4118](https://github.com/DenisSergeevitch/whales2human/pull/4118)
- **Frozen plan:** [`experiments/s299r-rc-band-ratio-vs-depth/plan.md`](../../experiments/s299r-rc-band-ratio-vs-depth/plan.md) (committed in `73b83adbe` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/s299r-rc-band-ratio-vs-depth/score.py) · [`check.py`](../../experiments/s299r-rc-band-ratio-vs-depth/check.py) (`CHECK_PASS max_diff=8.674e-18`)
- **Dataset & earlier looks:** Reused `S299R` (`s299r_supplement.csv` / `Supplement_data.csv`, SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`, 15 tagged whales off Norway; Isojunno et al. 2021, *Marine Mammal Science*, 3S crews). Earlier looks on `S299R`: T-299, T-3519, T-3521, T-3526, T-3529, T-3621, T-3623, T-3624, T-3632, T-3634, T-4062–T-4076.

## Plain-language summary

Within baseline (`ExposureType == 'BP'`) regular click (`RC`) trains in reused `S299R`, does starting depth (`depth_first`) predict the band-level RMS difference (`rms2_25 - rms1_25`) within each whale? Across `15` qualifying whales (`5828` items), `P1` is **`-0.0074`** (`8/15` positive whales, `p = 0.8769`, 95% CI `[-0.0985, 0.0793]`). Guards: `G1` `-0.0126` (`U=15`, `p=0.7951`), `G2` `-0.0058` (`U=15`, `p=0.9177`), `G3` `0.0013` (`U=15`, `p=0.9785`), `G4` `0.0020` (`U=15`, `p=0.9711`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Units (whales) | Items | `mean_stat` | `p_val` | Pos whales | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (Baseline `RC` trains (`ExposureType == 'BP'`, finite `depth_first`, `rms1_25`, `rms2_25`; `>= 6` trains/whale).) | 15 | 5828 | `-0.0074` | `0.8769` | `8/15` | `[-0.0985, 0.0793]` |
| **`G1`** (Include all exposure types (`>= 6` trains/whale).) | 15 | 6765 | `-0.0126` | `0.7951` | `7/15` | `[-0.1031, 0.0756]` |
| **`G2`** (Restricted to baseline `RC` trains in `state == '3'` (`>= 6` trains/whale).) | 15 | 3775 | `-0.0058` | `0.9177` | `7/15` | `[-0.1107, 0.0966]` |
| **`G3`** (Restricted to baseline `RC` trains with `depth_first >= 200` m (`>= 6` trains/whale).) | 15 | 3296 | `0.0013` | `0.9785` | `7/15` | `[-0.1018, 0.1017]` |
| **`G4`** (Restricted to baseline `RC` trains with `ClickN >= 20` (`>= 6` trains/whale).) | 15 | 5008 | `0.0020` | `0.9711` | `4/15` | `[-0.0900, 0.0916]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Depth-dependent ambient sea-surface noise attenuation in the lower frequency band (`rms1_25`) or tag hydrodynamic flow noise varying with depth.
- **Next decisive test:** Compare click spectral tilt against depth after subtracting silent-pause ambient noise in each band on independent DTAG recordings.



## `BP` Row-Label Clarification & Deduplicated Pre-Sonar Date-Grouped Sensitivity

**Labeling clarification:** In `S299R`, `ExposureType == 'BP'` is a row-level recording category that also recurs **after** a tag's first active sonar exposure (`CAS`/`HPS`/`MPS`), and the table contains repeated `(ind, sfromtot)` entries (e.g., `sw16_134b` at `7955.6 s`). The frozen scores above are therefore reported as all-`BP` row summaries. 

**Deduplicated pre-sonar sensitivity (one row per `(ind, sfromtot)` strictly before each tag's first `CAS`/`HPS`/`MPS`, with same-day tags grouped by deployment date `ind[:-1]`):** `3622` distinct trains across `15` tags (`tag mean = -0.0718`) and `12` deployment dates: **`-0.0947`** (`4/12` positive dates, exact two-sided sign-flip `p = 0.0786`).

## Reproduction

```bash
python3 -I experiments/s299r-rc-band-ratio-vs-depth/score.py --self-test
python3 -I experiments/s299r-rc-band-ratio-vs-depth/score.py --data-dir "$D" --json-out "$D/t4118.json"
python3 -I experiments/s299r-rc-band-ratio-vs-depth/check.py --data-dir "$D" --score-json "$D/t4118.json"
```
