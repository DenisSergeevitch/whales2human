# T-4074 · Post-train pause duration vs. start depth in reliable S299R RC trains (`12` day-clusters, `15` whales)

- **Verdict:** `NOT_SUPPORTED` (Stage 3; individual foraging kinematics/biosonar; zero listener or social-call claim; reused recordings)
- **PR:** [#4074](https://github.com/DenisSergeevitch/whales2human/pull/4074)
- **Frozen plan:** [`experiments/s299r-rc-pause-vs-depth/plan.md`](../../experiments/s299r-rc-pause-vs-depth/plan.md) (committed in `3d314fc3a` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s299r-rc-pause-vs-depth/score.py) · [`check.py`](../../experiments/s299r-rc-pause-vs-depth/check.py) (pure Python stdlib, max diff `2.776e-17`)
- **Dataset:** Reused `S299R` (`s299r_supplement.csv`, deduplicated on `(ind, sfromtot)`, cut strictly before each whale's first active sonar `CAS`/`HPS`/`MPS`, with a priori reliability filter `ClickN >= 5` and `ClickN / duration <= 5.0/s` on `RC` trains; credits Isojunno et al. 2021 / Sea Mammal Research Unit, St Andrews & FFI Norway).

## Plain-language summary

Within reliable regular search-click trains (`label == 'RC'`, `ClickN >= 5`, `rate <= 5/s`) followed by a positive recorded pause (`pausedur > 0`) before the first active sonar in `S299R`, does pause duration correlate with train start depth (`Spearman rho(depth_first, pausedur)`)? **The planned test did not pass (`NOT_SUPPORTED`).** Across `12` recording-day clusters (`15` whales, `2,246` observations), `P1` averages **`-0.0904`** (`4/12` positive days, exact two-sided `p_day = 0.25830`, 95% CI `[-0.2295, +0.0545]`), with guards `G1` `-0.1871` (`p = 0.00781`), `G2` `-0.0847` (`p = 0.26465`), `G3` `-0.0326` (`p = 0.72754`), `G4` `-0.0856` (`p = 0.22607`). Because the frozen `p_day < 0.01` gate across `P1` and `G1`–`G4` was not met, the verdict is `NOT_SUPPORTED` (note that a wide interval does not establish equivalence or zero effect).

## Observed results vs. pre-registered guards

| Spec | Day-clusters | Whales | Observations | `mean_stat` (rho) | Exact `p_day` | Pos days | 95% day-boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All depths, before first sonar (`ExposureType == 'BP'`), `pausedur > 0`) | 12 | 15 | 2,246 | `-0.0904` | `0.25830` | `4/12` | `[-0.2295, +0.0545]` |
| **`G1`** (Deep trains (`depth_first >= 200 m`)) | 10 | 12 | 1,328 | `-0.1871` | `0.00781` | `1/10` | `[-0.2633, -0.1037]` |
| **`G2`** (Strictly before first `NS` ship approach) | 12 | 15 | 1,642 | `-0.0847` | `0.26465` | `4/12` | `[-0.2196, +0.0511]` |
| **`G3`** (Mid-dive pause window (`5 < pausedur <= 60 s`)) | 12 | 15 | 1,858 | `-0.0326` | `0.72754` | `5/12` | `[-0.1935, +0.1398]` |
| **`G4`** (All `BP` rows (including post-exposure `BP`)) | 12 | 15 | 3,715 | `-0.0856` | `0.22607` | `3/12` | `[-0.2063, +0.0497]` |

## Strongest limitation & next decisive test

- **Strongest limitation:** `pausedur` in `S299R` includes both short mid-dive pauses and long inter-dive surface intervals unless windowed (`G3`), and all `15` whales (`12` day-clusters) are Norwegian males.
- **Next decisive test:** Test mid-dive silent-pause duration vs. depth strictly within the bottom phase of dives on multi-region DTAGs with continuous pressure profiles.

## Reproduction

```bash
python3 -I experiments/s299r-rc-pause-vs-depth/score.py --self-test
python3 -I experiments/s299r-rc-pause-vs-depth/score.py --data-dir "$D" --json-out "$D/t4074.json"
python3 -I experiments/s299r-rc-pause-vs-depth/check.py --data-dir "$D" --score-json "$D/t4074.json"
```
