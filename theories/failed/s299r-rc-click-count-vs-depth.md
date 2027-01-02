# T-4076 · Click count per reliable regular search train vs. start depth in S299R (`12` day-clusters, `15` whales)

- **Verdict:** `NOT_SUPPORTED` (Stage 3; individual foraging kinematics/biosonar; zero listener or social-call claim; reused recordings)
- **PR:** [#4076](https://github.com/DenisSergeevitch/whales2human/pull/4076)
- **Frozen plan:** [`experiments/s299r-rc-click-count-vs-depth/plan.md`](../../experiments/s299r-rc-click-count-vs-depth/plan.md) (committed in `d47c8bea9` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s299r-rc-click-count-vs-depth/score.py) · [`check.py`](../../experiments/s299r-rc-click-count-vs-depth/check.py) (pure Python stdlib, max diff `5.551e-17`)
- **Dataset:** Reused `S299R` (`s299r_supplement.csv`, deduplicated on `(ind, sfromtot)`, cut strictly before each whale's first active sonar `CAS`/`HPS`/`MPS`, with a priori reliability filter `ClickN >= 5` and `ClickN / duration <= 5.0/s` on `RC` trains; credits Isojunno et al. 2021 / Sea Mammal Research Unit, St Andrews & FFI Norway).

*Added 2 January 2027 by @sergey-nechaev ([#5512](https://github.com/DenisSergeevitch/whales2human/pull/5512)):* The authors of the table keep trains of *more* than 5 clicks, this test those of 5 or more. Without the 20 trains of exactly 5 clicks `G1` has p .0083 in place of .0127, and the frozen rule gives `SUPPORTED`. In 13 of 20 copies that lack 1,478 trains drawn by lot, as many as are doubtful in all, it does so too, and in 11 of 20 more that keep the doubtful ones: the verdict hangs on the limit of .01 ([T-5512](../../experiments/norway-trains/README.md)).

## Plain-language summary

Within reliable regular search-click trains (`label == 'RC'`, `ClickN >= 5`, `rate <= 5/s`) before the first active sonar in `S299R`, does total click count per train (`ClickN`) decrease or increase with train start depth (`Spearman rho(depth_first, ClickN)`)? **The planned test did not pass (`NOT_SUPPORTED`).** Across `12` recording-day clusters (`15` whales, `3,172` observations), `P1` averages **`-0.3151`** (`0/12` positive days, exact two-sided `p_day = 0.00049`, 95% CI `[-0.4128, -0.2266]`), with guards `G1` `-0.2157` (`p = 0.01270`), `G2` `-0.3060` (`p = 0.00049`), `G3` `-0.3461` (`p = 0.00049`), `G4` `-0.3148` (`p = 0.00049`). Because the frozen `p_day < 0.01` gate across `P1` and `G1`–`G4` was not met, the verdict is `NOT_SUPPORTED` (note that a wide interval does not establish equivalence or zero effect).

## Observed results vs. pre-registered guards

| Spec | Day-clusters | Whales | Observations | `mean_stat` (rho) | Exact `p_day` | Pos days | 95% day-boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All depths, before first sonar (`ExposureType == 'BP'`), reliable `RC` trains) | 12 | 15 | 3,172 | `-0.3151` | `0.00049` | `0/12` | `[-0.4128, -0.2266]` |
| **`G1`** (Deep trains (`depth_first >= 200 m`)) | 12 | 14 | 2,017 | `-0.2157` | `0.01270` | `3/12` | `[-0.3354, -0.0799]` |
| **`G2`** (Strictly before first `NS` ship approach) | 12 | 15 | 2,328 | `-0.3060` | `0.00049` | `0/12` | `[-0.4051, -0.2143]` |
| **`G3`** (Subset with `nextLabel == 'BUZZ'` only) | 12 | 15 | 921 | `-0.3461` | `0.00049` | `0/12` | `[-0.4294, -0.2535]` |
| **`G4`** (Stricter `T-316` cut (`ClickN > 5`)) | 12 | 15 | 3,152 | `-0.3148` | `0.00049` | `0/12` | `[-0.4126, -0.2258]` |

## Strongest limitation & next decisive test

- **Strongest limitation:** All `15` whales (`12` day-clusters) are Norwegian males, and `depth_first` mixes between-dive depth differences with within-dive variation (leaving their relative balance open, as in `T-3632`).
- **Next decisive test:** Test click count per regular search train vs. depth separately within bottom phases on multi-region pelagic DTAGs.

## Reproduction

```bash
python3 -I experiments/s299r-rc-click-count-vs-depth/score.py --self-test
python3 -I experiments/s299r-rc-click-count-vs-depth/score.py --data-dir "$D" --json-out "$D/t4076.json"
python3 -I experiments/s299r-rc-click-count-vs-depth/check.py --data-dir "$D" --score-json "$D/t4076.json"
```
