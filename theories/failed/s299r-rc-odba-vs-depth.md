# T-4072 · Dynamic body acceleration (odba_rms) vs. start depth in reliable S299R RC trains (`12` day-clusters, `15` whales)

- **Verdict:** `NOT_SUPPORTED` (Stage 3; individual foraging kinematics/biosonar; zero listener or social-call claim; reused recordings)
- **PR:** [#4072](https://github.com/DenisSergeevitch/whales2human/pull/4072)
- **Frozen plan:** [`experiments/s299r-rc-odba-vs-depth/plan.md`](../../experiments/s299r-rc-odba-vs-depth/plan.md) (committed in `978fffbe9` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s299r-rc-odba-vs-depth/score.py) · [`check.py`](../../experiments/s299r-rc-odba-vs-depth/check.py) (pure Python stdlib, max diff `0.000e+00`)
- **Dataset:** Reused `S299R` (`s299r_supplement.csv`, deduplicated on `(ind, sfromtot)`, cut strictly before each whale's first active sonar `CAS`/`HPS`/`MPS`, with a priori reliability filter `ClickN >= 5` and `ClickN / duration <= 5.0/s` on `RC` trains; credits Isojunno et al. 2021 / Sea Mammal Research Unit, St Andrews & FFI Norway).

## Plain-language summary

Within reliable regular search-click trains (`label == 'RC'`, `ClickN >= 5`, `rate <= 5/s`) before the first active sonar in `S299R`, does dynamic body acceleration (`odba_rms`) systematically increase or decrease with train start depth (`depth_first`)? **The planned test did not pass (`NOT_SUPPORTED`).** Across `12` recording-day clusters (`15` whales, `3,172` observations), `P1` averages **`+0.2707`** (`11/12` positive days, exact two-sided `p_day = 0.00098`, 95% CI `[+0.1921, +0.3423]`), with guards `G1` `+0.2701` (`p = 0.00293`), `G2` `+0.2834` (`p = 0.00049`), `G3` `+0.0576` (`p = 0.27051`), `G4` `+0.2437` (`p = 0.00098`). Because the frozen `p_day < 0.01` gate across `P1` and `G1`–`G4` was not met, the verdict is `NOT_SUPPORTED` (note that a wide interval does not establish equivalence or zero effect).

## Observed results vs. pre-registered guards

| Spec | Day-clusters | Whales | Observations | `mean_stat` (rho) | Exact `p_day` | Pos days | 95% day-boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All depths, before first sonar (`ExposureType == 'BP'`), reliable `RC` trains) | 12 | 15 | 3,172 | `+0.2707` | `0.00098` | `11/12` | `[+0.1921, +0.3423]` |
| **`G1`** (Deep trains (`depth_first >= 200 m`)) | 12 | 14 | 2,017 | `+0.2701` | `0.00293` | `10/12` | `[+0.1434, +0.3973]` |
| **`G2`** (Strictly before first `NS` ship approach) | 12 | 15 | 2,328 | `+0.2834` | `0.00049` | `12/12` | `[+0.2215, +0.3437]` |
| **`G3`** (Alternate locomotor metric: fluke-stroke rate `fluken / duration`) | 12 | 15 | 3,172 | `+0.0576` | `0.27051` | `7/12` | `[-0.0325, +0.1524]` |
| **`G4`** (All `BP` rows (including post-exposure `BP`)) | 12 | 15 | 5,141 | `+0.2437` | `0.00098` | `11/12` | `[+0.1719, +0.3050]` |

## Strongest limitation & next decisive test

- **Strongest limitation:** Train start depth pools descent, bottom, and ascent phases (depth `>= 200 m` does not isolate bottom phase), and all `15` whales (`12` day-clusters) are Norwegian males.
- **Next decisive test:** Test depth vs. `odba_rms` separately within descent, bottom, and ascent phases on multi-region DTAGs with continuous pressure and tri-axial accelerometry.

## Reproduction

```bash
python3 -I experiments/s299r-rc-odba-vs-depth/score.py --self-test
python3 -I experiments/s299r-rc-odba-vs-depth/score.py --data-dir "$D" --json-out "$D/t4072.json"
python3 -I experiments/s299r-rc-odba-vs-depth/check.py --data-dir "$D" --score-json "$D/t4072.json"
```
