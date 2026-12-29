# T-3623 · Within-buzz duration vs. body acceleration (`odba_rms`) in `S299R` collapses in deep buzzes (`>= 200 m`)

- **Verdict:** `NOT_SUPPORTED` (Stage 3; individual foraging kinematics; zero listener or social-call claim; reused recordings)
- **PR:** [#3623](https://github.com/DenisSergeevitch/whales2human/pull/3623)
- **Frozen plan:** [`experiments/s299r-buzz-duration-vs-odba/plan.md`](../../experiments/s299r-buzz-duration-vs-odba/plan.md) (committed in `57fcaf8bb` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s299r-buzz-duration-vs-odba/score.py) · [`check.py`](../../experiments/s299r-buzz-duration-vs-odba/check.py) (pure Python stdlib, max diff `9.770e-15`)
- **Dataset:** Reused `S299R` (`s299r_supplement.csv`, deduplicated on `(ind, sfromtot)`, cut before each whale's first active sonar `CAS`/`HPS`/`MPS`, `label == "BUZZ"`, day-clustered; credits Isojunno et al. 2021 / Sea Mammal Research Unit, St Andrews & FFI Norway).

## Plain-language summary

Within foraging buzzes before the first active sonar in `S299R`, do longer buzzes systematically have higher dynamic body acceleration (`odba_rms`)? Across all depths (`P1`, `12` day-clusters, `15` whales, `1,074` buzzes), Spearman `rho(duration, odba_rms)` is positive (`+0.2137`, `10/12` pos, exact `p_day = 0.00488`), and `G2` (strictly before first `NS`: `+0.2399`, `p = 0.00391`), `G3` (linear-depth partial OLS: `+0.1769`, `p = 0.00830`), and `G4` (all `BP`: `+0.3101`, `p = 0.00244`) all pass `p < 0.01`. **However, restricting to deep foraging buzzes (`G1`, `depth_first >= 200 m`, `11` day-clusters, `13` whales, `809` buzzes) lowers the correlation to `+0.0841` (`7/11` pos, exact `p_day = 0.3447`, 95% CI `[-0.0597, +0.2483]`)**, failing the frozen `G1 < 0.01` gate (`NOT_SUPPORTED`). Because `P1` and `G1` use different whale panels (`15` vs. `13` whales) and removing shallow rows changes within-whale ranks — and in review `@DenisSergeevitch` noted that on the `7` whales with `>= 10` qualifying buzzes in each depth band, shallow is `+0.1051` vs. deep `+0.1386` — these tests cannot establish that the shallow association is stronger or drives the overall result; depth-regime dependence remains an open hypothesis.

## Observed results vs. pre-registered guards

| Spec | Metric | Day-clusters | Whales | Buzzes | `mean_stat` | Exact `p_day` | Pos days | 95% day-boot CI |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1` (before first sonar, all depths)** | Spearman `rho` | 12 | 15 | 1,074 | `+0.2137` | `0.00488` | `10/12` | `[+0.0984, +0.3336]` |
| **`G1` (deep `depth_first >= 200 m`)** | Spearman `rho` | 11 | 13 | 809 | `+0.0841` | `0.34473` | `7/11` | `[-0.0597, +0.2483]` |
| **`G2` (strictly before first `NS`)** | Spearman `rho` | 12 | 15 | 808 | `+0.2399` | `0.00391` | `10/12` | `[+0.1218, +0.3635]` |
| **`G3` (partial OLS `ln(odba) ~ ln(dur) + depth_km`)** | Partial slope | 12 | 15 | 1,074 | `+0.1769` | `0.00830` | `10/12` | `[+0.0801, +0.2741]` |
| **`G4` (all `BP` rows)** | Spearman `rho` | 12 | 15 | 1,651 | `+0.3101` | `0.00244` | `11/12` | `[+0.1801, +0.4443]` |

## Strongest limitation & next decisive test

- **Strongest limitation:** `S299R` has only `11` qualifying day-clusters (`13` whales) for deep buzzes (`>= 200 m`), and `odba_rms` is averaged over the whole buzz (so a brief high-acceleration capture spike at the end of a long buzz gets diluted differently from a continuous chase).
- **Next decisive test:** Run a matched within-whale comparison (with uncertainty) of peak-instantaneous jerk/ODBA and buzz-mean ODBA across shallow (`< 200 m`) vs. deep (`>= 200 m`) buzzes on a larger multi-region DTAG dataset to test whether any depth-regime difference exists.

## Reproduction

```bash
python3 -I experiments/s299r-buzz-duration-vs-odba/score.py --self-test
python3 -I experiments/s299r-buzz-duration-vs-odba/score.py --data-dir "$D" --json-out "$D/t3623.json"
python3 -I experiments/s299r-buzz-duration-vs-odba/check.py --data-dir "$D" --score-json "$D/t3623.json"
```
