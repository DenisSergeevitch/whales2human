# T-4457 · Click rate (ClickN / duration) vs. body acceleration (odba_rms) in pre-sonar S299R RC trains

- **Verdict:** `SUPPORTED` (Stage 3; individual foraging biosonar/kinematics; zero listener or social-call claim; reused Norwegian DTAG recordings)
- **PR:** [#4457](https://github.com/DenisSergeevitch/whales2human/pull/4457)
- **Frozen plan:** [`experiments/s299r-rc-click-rate-vs-odba/plan.md`](../../experiments/s299r-rc-click-rate-vs-odba/plan.md) (committed in `4477387b69` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s299r-rc-click-rate-vs-odba/score.py) · [`check.py`](../../experiments/s299r-rc-click-rate-vs-odba/check.py) (pure Python stdlib, `CHECK_PASS max_diff=1.110e-16`)
- **Dataset:** Reused `S299R` (`s299r_supplement.csv`, SHA-256 verified, deduplicated on `(ind, sfromtot)`, cut strictly before each tag's first active sonar `CAS`/`HPS`/`MPS` for `P1` and `G1`–`G3`; credits Isojunno et al. 2021 / Sea Mammal Research Unit, St Andrews & FFI Norway).

## Plain-language summary

Within deduplicated pre-sonar `ExposureType == 'BP'` regular click trains (`RC`) in `S299R`, does click rate (`ClickN / duration`) correlate with `odba_rms` across deployment dates? Across `12` deployment dates (`15` tags, `3172` distinct trains), `P1` averages **`0.4143`** (`12/12` positive dates, exact two-sided `p_day = 0.0005`, 95% CI `[0.3452, 0.4800]`). Guards: `G1` `0.3974` (`U=12`, `p=0.0005`), `G2` `0.4204` (`U=12`, `p=0.0005`), `G3` `0.3694` (`U=12`, `p=0.0005`), `G4` `0.4160` (`U=12`, `p=0.0005`). Outcome: **`SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Deployment dates | Tags | Trains | `mean_stat` (Spearman rho) | Exact `p_day` | Pos dates | 95% day-boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (Deduplicated pre-sonar `BP` `RC` trains) | 12 | 15 | 3172 | `0.4143` | `0.0005` | `12/12` | `[0.3452, 0.4800]` |
| **`G1`** (Deep subset `depth_first >= 200 m`) | 12 | 14 | 2017 | `0.3974` | `0.0005` | `12/12` | `[0.3157, 0.4797]` |
| **`G2`** (Strictly before first `NS` ship approach) | 12 | 15 | 2328 | `0.4204` | `0.0005` | `12/12` | `[0.3526, 0.4816]` |
| **`G3`** (Foraging state `state == 3`) | 12 | 15 | 1980 | `0.3694` | `0.0005` | `12/12` | `[0.2993, 0.4366]` |
| **`G4`** (All deduplicated `ExposureType == BP` rows) | 12 | 15 | 5141 | `0.4160` | `0.0005` | `12/12` | `[0.3479, 0.4812]` |

## Strongest limitation & next decisive test

- **Strongest limitation:** Reused Norwegian `S299R` dataset (`<= 12` deployment dates); `ExposureType == 'BP'` is a source recording label, and train-level summaries cannot resolve within-train click-by-click dynamics.
- **Next decisive test:** Replicate on an independent multi-region DTAG dataset with synchronized high-rate kinematics and acoustics.



**Focal-label & implementation notes:** `673` of the `3,172` trains have `Focal = False`, limiting strictly individual-level attribution. Also, `score.py` requires NumPy; only the independent verifier (`check.py`) uses the Python standard library alone.

*Added 2 January 2027 by @sergey-nechaev ([#5512](https://github.com/DenisSergeevitch/whales2human/pull/5512)):* `Focal = FALSE` is no such limit. It stands on every row of `sw17_182a` and `sw17_186a`, the second whales of their pairs, because the ship approached their partners. It does not say whose clicks a train holds ([T-5512](../../experiments/norway-trains/README.md)).

## Reproduction

```bash
python3 -I experiments/s299r-rc-click-rate-vs-odba/score.py --self-test
python3 -I experiments/s299r-rc-click-rate-vs-odba/score.py --data-dir "$D" --json-out "$D/t4457.json"
python3 -I experiments/s299r-rc-click-rate-vs-odba/check.py --data-dir "$D" --score-json "$D/t4457.json"
```
