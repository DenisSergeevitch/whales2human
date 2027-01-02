# T-3624 · Fluke-stroke rate does not predict regular search-click pace (`ICI_med`) in deep reliable `S299R` trains (`12` day-clusters, `15` whales)

- **Verdict:** `NOT_SUPPORTED` (Stage 3; individual foraging locomotion–biosonar coupling; zero listener or social-call claim; reused recordings)
- **PR:** [#3624](https://github.com/DenisSergeevitch/whales2human/pull/3624)
- **Frozen plan:** [`experiments/s299r-rc-fluke-rate-vs-click-pace/plan.md`](../../experiments/s299r-rc-fluke-rate-vs-click-pace/plan.md) (committed in `44a646b34` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s299r-rc-fluke-rate-vs-click-pace/score.py) · [`check.py`](../../experiments/s299r-rc-fluke-rate-vs-click-pace/check.py) (pure Python stdlib, max diff `5.551e-16`)
- **Dataset:** Reused `S299R` (`s299r_supplement.csv`, deduplicated on `(ind, sfromtot)`, cut before each whale's first active sonar `CAS`/`HPS`/`MPS`, with a priori reliability filter `ClickN >= 5` and `ClickN / duration <= 5.0/s` per Isojunno et al. 2021 §2.3/§3.1; credits Isojunno et al. 2021 / Sea Mammal Research Unit, St Andrews & FFI Norway).

## Plain-language summary

Within a priori reliable regular search-click trains before the first active sonar in `S299R`, does higher swimming effort (fluke-stroke rate `fluken / duration`, Hz) predict shorter inter-click intervals (`ICI_med`)? **The planned test did not pass (`NOT_SUPPORTED`).** Across all depths (`P1`, `12` day-clusters, `15` whales, `3,172` trains), within-whale Spearman `rho(stroke_rate, ICI_med)` is `-0.1096` (`2/12` positive) and misses the frozen `p < 0.01` gate (exact `p_day = 0.01172`; strictly before first `NS` `G2`: `-0.1087`, `p = 0.01807`). Restricting to trains starting at `depth_first >= 200 m` (`G1`, `12` day-clusters, `14` whales, `2,017` trains) reduces the estimate to **`-0.0137`** (`6/12` positive, exact `p_day = 0.5854`, 95% CI `[-0.0583, +0.0356]`), missing the planned threshold. Because the deep interval spans `-0.0583` to `+0.0356` and no equivalence margin was tested, this result does not establish decoupling; and while shallow trains (`< 200 m`) show a stronger negative association, starting shallower than `200 m` alone does not establish transit, so a transit explanation remains tentative.

*Added 2 January 2027 by @sergey-nechaev ([#5512](https://github.com/DenisSergeevitch/whales2human/pull/5512)):* The authors of the table keep trains of *more* than 5 clicks, this test those of 5 or more. Without the 20 trains of exactly 5 clicks `P1` has p .0073 and passes the gate of .01. In 20 copies that lack 1,478 trains drawn by lot, as many as are doubtful in all, it does so seven times, and in 20 more that keep the doubtful ones five times. `G1` fails on every copy, so the verdict stays ([T-5512](../../experiments/norway-trains/README.md)).

## Observed results vs. pre-registered guards

| Spec | Metric | Day-clusters | Whales | Trains | `mean_stat` | Exact `p_day` | Pos days | 95% day-boot CI |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1` (all depths, before first sonar)** | Spearman `rho` | 12 | 15 | 3,172 | `-0.1096` | `0.01172` | `2/12` | `[-0.1806, -0.0426]` |
| **`G1` (deep `depth_first >= 200 m`)** | Spearman `rho` | 12 | 14 | 2,017 | `-0.0137` | `0.58545` | `6/12` | `[-0.0583, +0.0356]` |
| **`G2` (strictly before first `NS`)** | Spearman `rho` | 12 | 15 | 2,328 | `-0.1087` | `0.01807` | `2/12` | `[-0.2034, -0.0346]` |
| **`G3` (partial OLS `ln(ICI) ~ sr + z + \|v\|`)** | Partial slope | 12 | 15 | 3,172 | `-0.7137` | `0.00391` | `3/12` | `[-1.0541, -0.3853]` |
| **`G4` (`T-316` cut `ClickN > 5`)** | Spearman `rho` | 12 | 15 | 3,152 | `-0.1193` | `0.00732` | `2/12` | `[-0.1886, -0.0531]` |

## Strongest limitation & next decisive test

- **Strongest limitation:** `fluken / duration` is a train-level average stroke rate across `15` Norwegian whales (`12` day-clusters) without direct swim-speed (flow-noise/speed-sensor) measurements, so gliding bouts with nonzero speed are conflated with slow swimming.
- **Next decisive test:** Pair calibrated DTAG swim-speed sensors (`m/s`) with click-by-click `ICI` during deep (`>= 200 m`) level-depth search phases to test whether true forward speed (rather than fluke-stroke rate) regulates spatial click spacing.

## Reproduction

```bash
python3 -I experiments/s299r-rc-fluke-rate-vs-click-pace/score.py --self-test
python3 -I experiments/s299r-rc-fluke-rate-vs-click-pace/score.py --data-dir "$D" --json-out "$D/t3624.json"
python3 -I experiments/s299r-rc-fluke-rate-vs-click-pace/check.py --data-dir "$D" --score-json "$D/t3624.json"
```
