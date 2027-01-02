# T-4071 · Foraging buzz duration vs. preceding reliable RC train duration in S299R (`12` day-clusters, `15` whales)

- **Verdict:** `NOT_SUPPORTED` (Stage 3; individual foraging kinematics/biosonar; zero listener or social-call claim; reused recordings)
- **PR:** [#4071](https://github.com/DenisSergeevitch/whales2human/pull/4071)
- **Frozen plan:** [`experiments/s299r-buzz-duration-vs-preceding-rc-dur/plan.md`](../../experiments/s299r-buzz-duration-vs-preceding-rc-dur/plan.md) (committed in `2fe8657da` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s299r-buzz-duration-vs-preceding-rc-dur/score.py) · [`check.py`](../../experiments/s299r-buzz-duration-vs-preceding-rc-dur/check.py) (pure Python stdlib, max diff `4.163e-17`)
- **Dataset:** Reused `S299R` (`s299r_supplement.csv`, deduplicated on `(ind, sfromtot)`, cut strictly before each whale's first active sonar `CAS`/`HPS`/`MPS`, with a priori reliability filter `ClickN >= 5` and `ClickN / duration <= 5.0/s` on `RC` trains; credits Isojunno et al. 2021 / Sea Mammal Research Unit, St Andrews & FFI Norway).

## Plain-language summary

Across paired `RC -> BUZZ` transitions (`<= 60 s`, reliable `RC`) before the first active sonar in `S299R`, does the duration of the preceding regular click train predict the duration of the ensuing foraging buzz (`Spearman rho(dur_prev_RC, dur_BUZZ)`)? **The planned test did not pass (`NOT_SUPPORTED`).** Across `12` recording-day clusters (`15` whales, `917` observations), `P1` averages **`-0.0931`** (`4/12` positive days, exact two-sided `p_day = 0.06396`, 95% CI `[-0.1789, -0.0116]`), with guards `G1` `-0.1465` (`p = 0.00781`), `G2` `-0.1215` (`p = 0.07568`), `G3` `-0.0396` (`p = 0.28809`), `G4` `-0.1998` (`p = 0.00195`). Because the frozen `p_day < 0.01` gate across `P1` and `G1`–`G4` was not met, the verdict is `NOT_SUPPORTED` (note that a wide interval does not establish equivalence or zero effect).

## Observed results vs. pre-registered guards

| Spec | Day-clusters | Whales | Observations | `mean_stat` (rho / slope) | Exact `p_day` | Pos days | 95% day-boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All depths, before first sonar (`ExposureType == 'BP'`), `RC -> BUZZ` within `60 s`) | 12 | 15 | 917 | `-0.0931` | `0.06396` | `4/12` | `[-0.1789, -0.0116]` |
| **`G1`** (Deep buzzes (`depth_first >= 200 m`)) | 9 | 11 | 656 | `-0.1465` | `0.00781` | `1/9` | `[-0.2174, -0.0746]` |
| **`G2`** (Strictly before first `NS` ship approach) | 12 | 15 | 682 | `-0.1215` | `0.07568` | `3/12` | `[-0.2355, -0.0076]` |
| **`G3`** (Partial OLS `ln(dur_BUZZ) ~ ln(dur_RC) + depth_first + odba_rms`) | 12 | 15 | 917 | `-0.0396` | `0.28809` | `4/12` | `[-0.1021, +0.0284]` |
| **`G4`** (All `BP` rows (including post-exposure `BP`)) | 12 | 15 | 1,403 | `-0.1998` | `0.00195` | `1/12` | `[-0.2733, -0.1168]` |

## Strongest limitation & next decisive test

- **Strongest limitation:** All `15` whales (`12` day-clusters) are Norwegian males, and `S299R` does not distinguish successful captures from aborted chases.
- **Next decisive test:** Test search-train duration vs. buzz duration on multi-region DTAGs with independent prey-echo or jerk-based capture success indicators.

## Reproduction

```bash
python3 -I experiments/s299r-buzz-duration-vs-preceding-rc-dur/score.py --self-test
python3 -I experiments/s299r-buzz-duration-vs-preceding-rc-dur/score.py --data-dir "$D" --json-out "$D/t4071.json"
python3 -I experiments/s299r-buzz-duration-vs-preceding-rc-dur/check.py --data-dir "$D" --score-json "$D/t4071.json"
```
