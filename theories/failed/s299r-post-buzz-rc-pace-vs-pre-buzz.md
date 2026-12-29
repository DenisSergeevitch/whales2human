# T-4070 · Post-buzz vs. pre-buzz reliable RC median click pace (ICI_med) in S299R (`10` day-clusters, `12` whales)

- **Verdict:** `NOT_SUPPORTED` (Stage 3; individual foraging kinematics/biosonar; zero listener or social-call claim; reused recordings)
- **PR:** [#4070](https://github.com/DenisSergeevitch/whales2human/pull/4070)
- **Frozen plan:** [`experiments/s299r-post-buzz-rc-pace-vs-pre-buzz/plan.md`](../../experiments/s299r-post-buzz-rc-pace-vs-pre-buzz/plan.md) (committed in `6e064cc28` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s299r-post-buzz-rc-pace-vs-pre-buzz/score.py) · [`check.py`](../../experiments/s299r-post-buzz-rc-pace-vs-pre-buzz/check.py) (pure Python stdlib, max diff `1.388e-17`)
- **Dataset:** Reused `S299R` (`s299r_supplement.csv`, deduplicated on `(ind, sfromtot)`, cut strictly before each whale's first active sonar `CAS`/`HPS`/`MPS`, with a priori reliability filter `ClickN >= 5` and `ClickN / duration <= 5.0/s` on `RC` trains; credits Isojunno et al. 2021 / Sea Mammal Research Unit, St Andrews & FFI Norway).

## Plain-language summary

Around a foraging buzz (`RC -> BUZZ -> RC`, each transition `<= 60 s`, reliable `RC` trains) before the first active sonar in `S299R`, does median inter-click interval (`ln(ICI_med_after / ICI_med_before)`) systematically lengthen or shorten after the buzz? **The planned test did not pass (`NOT_SUPPORTED`).** Across `10` recording-day clusters (`12` whales, `495` observations), `P1` averages **`-0.1056`** (`4/10` positive days, exact two-sided `p_day = 0.23438`, 95% CI `[-0.2863, +0.0162]`), with guards `G1` `-0.1048` (`p = 0.28906`), `G2` `-0.0848` (`p = 0.52734`), `G3` `-0.1058` (`p = 0.23242`), `G4` `-0.1709` (`p = 0.04785`). Because the frozen `p_day < 0.01` gate across `P1` and `G1`–`G4` was not met, the verdict is `NOT_SUPPORTED` (note that a wide interval does not establish equivalence or zero effect).

## Observed results vs. pre-registered guards

| Spec | Day-clusters | Whales | Observations | `mean_stat` (ln ratio) | Exact `p_day` | Pos days | 95% day-boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All depths, before first sonar (`ExposureType == 'BP'`), `RC -> BUZZ -> RC` within `60 s` each side) | 10 | 12 | 495 | `-0.1056` | `0.23438` | `4/10` | `[-0.2863, +0.0162]` |
| **`G1`** (Deep buzzes (`depth_first >= 200 m`)) | 9 | 10 | 397 | `-0.1048` | `0.28906` | `4/9` | `[-0.2849, +0.0326]` |
| **`G2`** (Strictly before first `NS` ship approach) | 9 | 11 | 374 | `-0.0848` | `0.52734` | `5/9` | `[-0.2731, +0.0488]` |
| **`G3`** (Tighter transition window (`<= 30 s` each side)) | 10 | 12 | 493 | `-0.1058` | `0.23242` | `4/10` | `[-0.2869, +0.0136]` |
| **`G4`** (All `BP` rows (including post-exposure `BP`)) | 11 | 13 | 747 | `-0.1709` | `0.04785` | `3/11` | `[-0.3702, -0.0222]` |

## Strongest limitation & next decisive test

- **Strongest limitation:** Compares train-level `ICI_med` across `9`–`11` Norwegian day-clusters and conditions on a reliable `RC` train occurring within `60 s` on both sides of the buzz.
- **Next decisive test:** Compare click-by-click `ICI` trajectories in the 10 clicks before vs. after verified buzzes on multi-region DTAGs.

## Reproduction

```bash
python3 -I experiments/s299r-post-buzz-rc-pace-vs-pre-buzz/score.py --self-test
python3 -I experiments/s299r-post-buzz-rc-pace-vs-pre-buzz/score.py --data-dir "$D" --json-out "$D/t4070.json"
python3 -I experiments/s299r-post-buzz-rc-pace-vs-pre-buzz/check.py --data-dir "$D" --score-json "$D/t4070.json"
```
