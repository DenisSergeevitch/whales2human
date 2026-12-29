# T-4450 · Body acceleration (odba_rms) vs. median click interval (ICI_med) in pre-sonar S299R RC trains

- **Verdict:** `SUPPORTED` (Stage 3; individual foraging biosonar/kinematics; zero listener or social-call claim; reused Norwegian DTAG recordings)
- **PR:** [#4450](https://github.com/DenisSergeevitch/whales2human/pull/4450)
- **Frozen plan:** [`experiments/s299r-rc-odba-vs-ici-med/plan.md`](../../experiments/s299r-rc-odba-vs-ici-med/plan.md) (committed in `20a6f6d6d8` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s299r-rc-odba-vs-ici-med/score.py) · [`check.py`](../../experiments/s299r-rc-odba-vs-ici-med/check.py) (pure Python stdlib, `CHECK_PASS max_diff=5.551e-17`)
- **Dataset:** Reused `S299R` (`s299r_supplement.csv`, SHA-256 verified, deduplicated on `(ind, sfromtot)`, cut strictly before each tag's first active sonar `CAS`/`HPS`/`MPS` for `P1` and `G1`–`G3`; credits Isojunno et al. 2021 / Sea Mammal Research Unit, St Andrews & FFI Norway).

## Plain-language summary

Within deduplicated pre-sonar `ExposureType == 'BP'` regular click trains (`RC`) in `S299R`, does body acceleration (`odba_rms`) correlate with median inter-click interval (`ICI_med`) across deployment dates? Across `12` deployment dates (`15` tags, `3172` distinct trains), `P1` averages **`-0.4216`** (`0/12` positive dates, exact two-sided `p_day = 0.0005`, 95% CI `[-0.4841, -0.3571]`). Guards: `G1` `-0.3883` (`U=12`, `p=0.0005`), `G2` `-0.4458` (`U=12`, `p=0.0005`), `G3` `-0.3799` (`U=12`, `p=0.0005`), `G4` `-0.4205` (`U=12`, `p=0.0005`). Outcome: **`SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Deployment dates | Tags | Trains | `mean_stat` (Spearman rho) | Exact `p_day` | Pos dates | 95% day-boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (Deduplicated pre-sonar `BP` `RC` trains) | 12 | 15 | 3172 | `-0.4216` | `0.0005` | `0/12` | `[-0.4841, -0.3571]` |
| **`G1`** (Deep subset `depth_first >= 200 m`) | 12 | 14 | 2017 | `-0.3883` | `0.0005` | `0/12` | `[-0.4621, -0.3172]` |
| **`G2`** (Strictly before first `NS` ship approach) | 12 | 15 | 2328 | `-0.4458` | `0.0005` | `0/12` | `[-0.5084, -0.3779]` |
| **`G3`** (Foraging state `state == 3`) | 12 | 15 | 1980 | `-0.3799` | `0.0005` | `0/12` | `[-0.4410, -0.3184]` |
| **`G4`** (All deduplicated `ExposureType == BP` rows) | 12 | 15 | 5141 | `-0.4205` | `0.0005` | `0/12` | `[-0.4833, -0.3582]` |

## Strongest limitation & next decisive test

- **Strongest limitation:** Reused Norwegian `S299R` dataset (`<= 12` deployment dates); `ExposureType == 'BP'` is a source recording label, and train-level summaries cannot resolve within-train click-by-click dynamics.
- **Next decisive test:** Replicate on an independent multi-region DTAG dataset with synchronized high-rate kinematics and acoustics.



**Implementation note:** `score.py` requires NumPy; only the independent verifier (`check.py`) uses the Python standard library alone.

## Reproduction

```bash
python3 -I experiments/s299r-rc-odba-vs-ici-med/score.py --self-test
python3 -I experiments/s299r-rc-odba-vs-ici-med/score.py --data-dir "$D" --json-out "$D/t4450.json"
python3 -I experiments/s299r-rc-odba-vs-ici-med/check.py --data-dir "$D" --score-json "$D/t4450.json"
```
