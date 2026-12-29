# T-4065 · Net vertical displacement rate during buzzes vs. preceding RC trains in S299R (`12` day-clusters, `15` whales)

- **Verdict:** `NOT_SUPPORTED` (Stage 3; individual foraging kinematics/biosonar; zero listener or social-call claim; reused recordings)
- **PR:** [#4065](https://github.com/DenisSergeevitch/whales2human/pull/4065)
- **Frozen plan:** [`experiments/s299r-buzz-vs-rc-vertical-excursion/plan.md`](../../experiments/s299r-buzz-vs-rc-vertical-excursion/plan.md) (committed in `91d3f5bbd` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s299r-buzz-vs-rc-vertical-excursion/score.py) · [`check.py`](../../experiments/s299r-buzz-vs-rc-vertical-excursion/check.py) (pure Python stdlib, max diff `3.469e-18`)
- **Dataset:** Reused `S299R` (`s299r_supplement.csv`, deduplicated on `(ind, sfromtot)`, cut strictly before each whale's first active sonar `CAS`/`HPS`/`MPS`, with a priori reliability filter `ClickN >= 5` and `ClickN / duration <= 5.0/s` on `RC` trains; credits Isojunno et al. 2021 / Sea Mammal Research Unit, St Andrews & FFI Norway).

## Plain-language summary

Does net endpoint-to-endpoint vertical displacement rate (`|depth_last - depth_first| / duration`, m/s) differ during foraging buzzes (`label == 'BUZZ'`) compared to the immediately preceding reliable regular click train (`label == 'RC'`, `nextLabel == 'BUZZ'`, within `60 s`) before the first active sonar in `S299R`? **The planned test did not pass (`NOT_SUPPORTED`).** Across `12` recording-day clusters (`15` whales, `917` observations), `P1` averages **`-0.0054`** (`5/12` positive days, exact two-sided `p_day = 0.79883`, 95% CI `[-0.0429, +0.0374]`), with guards `G1` `-0.0232` (`p = 0.38770`), `G2` `-0.0193` (`p = 0.33887`), `G3` `-0.0016` (`p = 0.94287`), `G4` `-0.0046` (`p = 0.74170`). Because the frozen `p_day < 0.01` gate across `P1` and `G1`–`G4` was not met, the verdict is `NOT_SUPPORTED` (note that a wide interval does not establish equivalence or zero effect).

## Observed results vs. pre-registered guards

| Spec | Day-clusters | Whales | Observations | `mean_stat` (m/s) | Exact `p_day` | Pos days | 95% day-boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All depths, before first sonar (`ExposureType == 'BP'`), paired `RC -> BUZZ` within `60 s`) | 12 | 15 | 917 | `-0.0054` | `0.79883` | `5/12` | `[-0.0429, +0.0374]` |
| **`G1`** (Deep buzzes (`depth_first >= 200 m`)) | 12 | 14 | 676 | `-0.0232` | `0.38770` | `3/12` | `[-0.0690, +0.0310]` |
| **`G2`** (Strictly before first `NS` ship approach) | 12 | 15 | 682 | `-0.0193` | `0.33887` | `4/12` | `[-0.0557, +0.0174]` |
| **`G3`** (Longer buzzes (`duration >= 5.0 s`)) | 12 | 15 | 861 | `-0.0016` | `0.94287` | `5/12` | `[-0.0375, +0.0401]` |
| **`G4`** (All `BP` rows (including post-exposure `BP`)) | 12 | 15 | 1,402 | `-0.0046` | `0.74170` | `6/12` | `[-0.0288, +0.0225]` |

## Strongest limitation & next decisive test

- **Strongest limitation:** `|depth_last - depth_first| / duration` measures net endpoint vertical speed rather than total vertical path length (so a U-turn inside a train cancels out), and all `15` whales (`12` day-clusters) are Norwegian males.
- **Next decisive test:** Compare continuous-pressure vertical path speed (`sum(|dz|)/dur`) against net endpoint vertical displacement during buzzes vs. search trains on multi-region DTAGs.

## Reproduction

```bash
python3 -I experiments/s299r-buzz-vs-rc-vertical-excursion/score.py --self-test
python3 -I experiments/s299r-buzz-vs-rc-vertical-excursion/score.py --data-dir "$D" --json-out "$D/t4065.json"
python3 -I experiments/s299r-buzz-vs-rc-vertical-excursion/check.py --data-dir "$D" --score-json "$D/t4065.json"
```
