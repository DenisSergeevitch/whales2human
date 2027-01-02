# T-4452 · Fluke stroke rate vs. median click interval (ICI_med) in pre-sonar S299R RC trains

- **Verdict:** `NOT_SUPPORTED` (Stage 3; individual foraging biosonar/kinematics; zero listener or social-call claim; reused Norwegian DTAG recordings)
- **PR:** [#4452](https://github.com/DenisSergeevitch/whales2human/pull/4452)
- **Frozen plan:** [`experiments/s299r-rc-fluke-rate-vs-ici-med/plan.md`](../../experiments/s299r-rc-fluke-rate-vs-ici-med/plan.md) (committed in `c12502ac29` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s299r-rc-fluke-rate-vs-ici-med/score.py) · [`check.py`](../../experiments/s299r-rc-fluke-rate-vs-ici-med/check.py) (pure Python stdlib, `CHECK_PASS max_diff=1.388e-17`)
- **Dataset:** Reused `S299R` (`s299r_supplement.csv`, SHA-256 verified, deduplicated on `(ind, sfromtot)`, cut strictly before each tag's first active sonar `CAS`/`HPS`/`MPS` for `P1` and `G1`–`G3`; credits Isojunno et al. 2021 / Sea Mammal Research Unit, St Andrews & FFI Norway).

## Plain-language summary

Within deduplicated pre-sonar `ExposureType == 'BP'` regular click trains (`RC`) in `S299R`, does fluke stroke rate (`fluken / duration`) correlate with `ICI_med` across deployment dates? Across `12` deployment dates (`15` tags, `3172` distinct trains), `P1` averages **`-0.1096`** (`2/12` positive dates, exact two-sided `p_day = 0.0117`, 95% CI `[-0.1804, -0.0415]`). Guards: `G1` `-0.0137` (`U=12`, `p=0.5854`), `G2` `-0.1087` (`U=12`, `p=0.0181`), `G3` `-0.1240` (`U=12`, `p=0.0098`), `G4` `-0.1212` (`U=12`, `p=0.0010`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Deployment dates | Tags | Trains | `mean_stat` (Spearman rho) | Exact `p_day` | Pos dates | 95% day-boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (Deduplicated pre-sonar `BP` `RC` trains) | 12 | 15 | 3172 | `-0.1096` | `0.0117` | `2/12` | `[-0.1804, -0.0415]` |
| **`G1`** (Deep subset `depth_first >= 200 m`) | 12 | 14 | 2017 | `-0.0137` | `0.5854` | `6/12` | `[-0.0576, 0.0342]` |
| **`G2`** (Strictly before first `NS` ship approach) | 12 | 15 | 2328 | `-0.1087` | `0.0181` | `2/12` | `[-0.2015, -0.0328]` |
| **`G3`** (Foraging state `state == 3`) | 12 | 15 | 1980 | `-0.1240` | `0.0098` | `3/12` | `[-0.1952, -0.0510]` |
| **`G4`** (All deduplicated `ExposureType == BP` rows) | 12 | 15 | 5144 | `-0.1212` | `0.0010` | `1/12` | `[-0.1682, -0.0736]` |

## Strongest limitation & next decisive test

- **Strongest limitation:** Reused Norwegian `S299R` dataset (`<= 12` deployment dates); `ExposureType == 'BP'` is a source recording label, and train-level summaries cannot resolve within-train click-by-click dynamics.
- **Next decisive test:** Replicate on an independent multi-region DTAG dataset with synchronized high-rate kinematics and acoustics.



**Focal-label limit:** The `3,172` trains include `673` marked `Focal = False`, so this result is interpreted strictly at the recording level (sound recorded alongside wearer movement).

*Added 2 January 2027 by @sergey-nechaev ([#5512](https://github.com/DenisSergeevitch/whales2human/pull/5512)):* `Focal = FALSE` is no such limit. It stands on every row of `sw17_182a` and `sw17_186a`, the second whales of their pairs, because the ship approached their partners. It does not say whose clicks a train holds. Without the doubtful trains (at most 5 clicks, or more than 5 a second; the table's authors leave them out) `P1` has p .0073 in place of .0117 and passes the limit of .01, as in 7 of 20 copies that lack 1,478 trains drawn by lot and in five of 20 more that keep the doubtful ones. The deep guard `G1` fails on every copy, so the verdict stays ([T-5512](../../experiments/norway-trains/README.md)).

## Reproduction

```bash
python3 -I experiments/s299r-rc-fluke-rate-vs-ici-med/score.py --self-test
python3 -I experiments/s299r-rc-fluke-rate-vs-ici-med/score.py --data-dir "$D" --json-out "$D/t4452.json"
python3 -I experiments/s299r-rc-fluke-rate-vs-ici-med/check.py --data-dir "$D" --score-json "$D/t4452.json"
```
