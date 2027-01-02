# T-4069 · Post-buzz vs. pre-buzz reliable RC train duration in S299R (`10` day-clusters, `12` whales)

- **Verdict:** `NOT_SUPPORTED` (Stage 3; individual foraging kinematics/biosonar; zero listener or social-call claim; reused recordings)
- **PR:** [#4069](https://github.com/DenisSergeevitch/whales2human/pull/4069)
- **Frozen plan:** [`experiments/s299r-post-buzz-rc-duration-vs-pre-buzz/plan.md`](../../experiments/s299r-post-buzz-rc-duration-vs-pre-buzz/plan.md) (committed in `b988548f8` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s299r-post-buzz-rc-duration-vs-pre-buzz/score.py) · [`check.py`](../../experiments/s299r-post-buzz-rc-duration-vs-pre-buzz/check.py) (pure Python stdlib, max diff `5.551e-17`)
- **Dataset:** Reused `S299R` (`s299r_supplement.csv`, deduplicated on `(ind, sfromtot)`, cut strictly before each whale's first active sonar `CAS`/`HPS`/`MPS`, with a priori reliability filter `ClickN >= 5` and `ClickN / duration <= 5.0/s` on `RC` trains; credits Isojunno et al. 2021 / Sea Mammal Research Unit, St Andrews & FFI Norway).

*Added 2 January 2027 by @sergey-nechaev ([#5512](https://github.com/DenisSergeevitch/whales2human/pull/5512)):* This test drops a buzz with a doubtful train (at most 5 clicks, or more than 5 a second; the table's authors leave these out) on either side. If those trains are left out *before* the neighbours are looked for, 831 buzzes count in place of 495 and the frozen rule gives `SUPPORTED` (`P1` +0.42, p .001, in place of +0.17, p .32). In 20 copies that lack as many trains drawn by lot it does so three times, on 385 to 422 buzzes, and in 20 more that keep the doubtful ones never, on 308 to 358 ([T-5512](../../experiments/norway-trains/README.md)).

## Plain-language summary

Around a foraging buzz (`RC -> BUZZ -> RC`, each transition `<= 60 s`, reliable `RC` trains) before the first active sonar in `S299R`, is the reliable regular click train immediately *after* the buzz systematically shorter or longer (`ln(dur_after / dur_before)`) than the train immediately *before* it? **The planned test did not pass (`NOT_SUPPORTED`).** Across `10` recording-day clusters (`12` whales, `495` observations), `P1` averages **`+0.1749`** (`8/10` positive days, exact two-sided `p_day = 0.32422`, 95% CI `[-0.1659, +0.4437]`), with guards `G1` `+0.3617` (`p = 0.00781`), `G2` `+0.3332` (`p = 0.03906`), `G3` `+0.1723` (`p = 0.33008`), `G4` `+0.1393` (`p = 0.35742`). Because the frozen `p_day < 0.01` gate across `P1` and `G1`–`G4` was not met, the verdict is `NOT_SUPPORTED` (note that a wide interval does not establish equivalence or zero effect).

## Observed results vs. pre-registered guards

| Spec | Day-clusters | Whales | Observations | `mean_stat` (ln ratio) | Exact `p_day` | Pos days | 95% day-boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All depths, before first sonar (`ExposureType == 'BP'`), `RC -> BUZZ -> RC` within `60 s` each side) | 10 | 12 | 495 | `+0.1749` | `0.32422` | `8/10` | `[-0.1659, +0.4437]` |
| **`G1`** (Deep buzzes (`depth_first >= 200 m`)) | 9 | 10 | 397 | `+0.3617` | `0.00781` | `8/9` | `[+0.1954, +0.5020]` |
| **`G2`** (Strictly before first `NS` ship approach) | 9 | 11 | 374 | `+0.3332` | `0.03906` | `8/9` | `[+0.0827, +0.5276]` |
| **`G3`** (Tighter transition window (`<= 30 s` each side)) | 10 | 12 | 493 | `+0.1723` | `0.33008` | `8/10` | `[-0.1747, +0.4319]` |
| **`G4`** (All `BP` rows (including post-exposure `BP`)) | 11 | 13 | 747 | `+0.1393` | `0.35742` | `9/11` | `[-0.1744, +0.3792]` |

## Strongest limitation & next decisive test

- **Strongest limitation:** Requires a reliable `RC` train within `60 s` on both sides of a buzz (excluding dive-ending buzzes), and all whales are Norwegian males (`S299R`).
- **Next decisive test:** Compare post-buzz vs. pre-buzz search-train durations on pelagic multi-region DTAGs with continuous dive-phase labels.

## Reproduction

```bash
python3 -I experiments/s299r-post-buzz-rc-duration-vs-pre-buzz/score.py --self-test
python3 -I experiments/s299r-post-buzz-rc-duration-vs-pre-buzz/score.py --data-dir "$D" --json-out "$D/t4069.json"
python3 -I experiments/s299r-post-buzz-rc-duration-vs-pre-buzz/check.py --data-dir "$D" --score-json "$D/t4069.json"
```
