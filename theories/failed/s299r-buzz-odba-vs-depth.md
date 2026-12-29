# T-4073 · Foraging buzz body acceleration (odba_rms) vs. start depth in S299R (`12` day-clusters, `15` whales)

- **Verdict:** `NOT_SUPPORTED` (Stage 3; individual foraging kinematics/biosonar; zero listener or social-call claim; reused recordings)
- **PR:** [#4073](https://github.com/DenisSergeevitch/whales2human/pull/4073)
- **Frozen plan:** [`experiments/s299r-buzz-odba-vs-depth/plan.md`](../../experiments/s299r-buzz-odba-vs-depth/plan.md) (committed in `083a06c63` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s299r-buzz-odba-vs-depth/score.py) · [`check.py`](../../experiments/s299r-buzz-odba-vs-depth/check.py) (pure Python stdlib, max diff `1.388e-17`)
- **Dataset:** Reused `S299R` (`s299r_supplement.csv`, deduplicated on `(ind, sfromtot)`, cut strictly before each whale's first active sonar `CAS`/`HPS`/`MPS`, with a priori reliability filter `ClickN >= 5` and `ClickN / duration <= 5.0/s` on `RC` trains; credits Isojunno et al. 2021 / Sea Mammal Research Unit, St Andrews & FFI Norway).

## Plain-language summary

Within foraging buzzes (`label == 'BUZZ'`) before the first active sonar in `S299R`, does dynamic body acceleration (`odba_rms`) systematically increase or decrease with buzz start depth (`depth_first`)? **The planned test did not pass (`NOT_SUPPORTED`).** Across `12` recording-day clusters (`15` whales, `1,074` observations), `P1` averages **`+0.0191`** (`8/12` positive days, exact two-sided `p_day = 0.83008`, 95% CI `[-0.1550, +0.1695]`), with guards `G1` `-0.0422` (`p = 0.62598`), `G2` `+0.0267` (`p = 0.77783`), `G3` `-0.0254` (`p = 0.50684`), `G4` `-0.0271` (`p = 0.79834`). Because the frozen `p_day < 0.01` gate across `P1` and `G1`–`G4` was not met, the verdict is `NOT_SUPPORTED` (note that a wide interval does not establish equivalence or zero effect).

## Observed results vs. pre-registered guards

| Spec | Day-clusters | Whales | Observations | `mean_stat` (rho) | Exact `p_day` | Pos days | 95% day-boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All depths, before first sonar (`ExposureType == 'BP'`), `BUZZ` trains) | 12 | 15 | 1,074 | `+0.0191` | `0.83008` | `8/12` | `[-0.1550, +0.1695]` |
| **`G1`** (Deep buzzes (`depth_first >= 200 m`)) | 11 | 13 | 809 | `-0.0422` | `0.62598` | `3/11` | `[-0.1940, +0.0930]` |
| **`G2`** (Strictly before first `NS` ship approach) | 12 | 15 | 808 | `+0.0267` | `0.77783` | `8/12` | `[-0.1604, +0.1857]` |
| **`G3`** (Alternate locomotor metric: fluke-stroke rate `fluken / duration`) | 12 | 15 | 1,074 | `-0.0254` | `0.50684` | `4/12` | `[-0.0930, +0.0476]` |
| **`G4`** (All `BP` rows (including post-exposure `BP`)) | 12 | 15 | 1,651 | `-0.0271` | `0.79834` | `8/12` | `[-0.2347, +0.1635]` |

## Strongest limitation & next decisive test

- **Strongest limitation:** All `15` whales (`12` day-clusters) are Norwegian males foraging across mixed pelagic and near-bottom layers, and `odba_rms` averages over the entire buzz.
- **Next decisive test:** Test peak jerk and `odba_rms` vs. buzz depth across pelagic vs. benthic prey layers on multi-region DTAGs.

## Reproduction

```bash
python3 -I experiments/s299r-buzz-odba-vs-depth/score.py --self-test
python3 -I experiments/s299r-buzz-odba-vs-depth/score.py --data-dir "$D" --json-out "$D/t4073.json"
python3 -I experiments/s299r-buzz-odba-vs-depth/check.py --data-dir "$D" --score-json "$D/t4073.json"
```
