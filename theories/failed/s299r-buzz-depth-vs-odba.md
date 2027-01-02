# T-4460 · Buzz starting depth (depth_first) vs. body acceleration (odba_rms) in pre-sonar S299R

- **Verdict:** `NOT_SUPPORTED` (Stage 3; individual foraging biosonar/kinematics; zero listener or social-call claim; reused Norwegian DTAG recordings)
- **PR:** [#4460](https://github.com/DenisSergeevitch/whales2human/pull/4460)
- **Frozen plan:** [`experiments/s299r-buzz-depth-vs-odba/plan.md`](../../experiments/s299r-buzz-depth-vs-odba/plan.md) (committed in `a4093775f3` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s299r-buzz-depth-vs-odba/score.py) · [`check.py`](../../experiments/s299r-buzz-depth-vs-odba/check.py) (pure Python stdlib, `CHECK_PASS max_diff=2.776e-17`)
- **Dataset:** Reused `S299R` (`s299r_supplement.csv`, SHA-256 verified, deduplicated on `(ind, sfromtot)`, cut strictly before each tag's first active sonar `CAS`/`HPS`/`MPS` for `P1` and `G1`–`G3`; credits Isojunno et al. 2021 / Sea Mammal Research Unit, St Andrews & FFI Norway).

## Plain-language summary

Within deduplicated pre-sonar `ExposureType == 'BP'` foraging buzzes (`BUZZ`) in `S299R`, does starting depth (`depth_first`) correlate with `odba_rms` across deployment dates? Across `12` deployment dates (`15` tags, `1074` distinct trains), `P1` averages **`0.0191`** (`8/12` positive dates, exact two-sided `p_day = 0.8301`, 95% CI `[-0.1529, 0.1690]`). Guards: `G1` `-0.0030` (`U=12`, `p=0.9746`), `G2` `0.0267` (`U=12`, `p=0.7778`), `G3` `0.0236` (`U=12`, `p=0.7979`), `G4` `-0.0271` (`U=12`, `p=0.7983`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Deployment dates | Tags | Trains | `mean_stat` (Spearman rho) | Exact `p_day` | Pos dates | 95% day-boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (Deduplicated pre-sonar `BP` `BUZZ` trains) | 12 | 15 | 1074 | `0.0191` | `0.8301` | `8/12` | `[-0.1529, 0.1690]` |
| **`G1`** (Deep subset `depth_first >= 200 m`) | 12 | 14 | 815 | `-0.0030` | `0.9746` | `4/12` | `[-0.1639, 0.1447]` |
| **`G2`** (Strictly before first `NS` ship approach) | 12 | 15 | 808 | `0.0267` | `0.7778` | `8/12` | `[-0.1609, 0.1839]` |
| **`G3`** (Foraging state `state == 3`) | 12 | 15 | 731 | `0.0236` | `0.7979` | `8/12` | `[-0.1551, 0.1770]` |
| **`G4`** (All deduplicated `ExposureType == BP` rows) | 12 | 15 | 1651 | `-0.0271` | `0.7983` | `8/12` | `[-0.2293, 0.1723]` |

## Strongest limitation & next decisive test

- **Strongest limitation:** Reused Norwegian `S299R` dataset (`<= 12` deployment dates); `ExposureType == 'BP'` is a source recording label, and train-level summaries cannot resolve within-train click-by-click dynamics.
- **Next decisive test:** Replicate on an independent multi-region DTAG dataset with synchronized high-rate kinematics and acoustics.

## Reproduction

```bash
python3 -I experiments/s299r-buzz-depth-vs-odba/score.py --self-test
python3 -I experiments/s299r-buzz-depth-vs-odba/score.py --data-dir "$D" --json-out "$D/t4460.json"
python3 -I experiments/s299r-buzz-depth-vs-odba/check.py --data-dir "$D" --score-json "$D/t4460.json"
```
