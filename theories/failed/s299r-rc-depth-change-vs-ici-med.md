# T-4455 · Net vertical displacement (depth_last - depth_first) vs. ICI_med in pre-sonar S299R RC trains

- **Verdict:** `NOT_SUPPORTED` (Stage 3; individual foraging biosonar/kinematics; zero listener or social-call claim; reused Norwegian DTAG recordings)
- **PR:** [#4455](https://github.com/DenisSergeevitch/whales2human/pull/4455)
- **Frozen plan:** [`experiments/s299r-rc-depth-change-vs-ici-med/plan.md`](../../experiments/s299r-rc-depth-change-vs-ici-med/plan.md) (committed in `04c6e5904c` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s299r-rc-depth-change-vs-ici-med/score.py) · [`check.py`](../../experiments/s299r-rc-depth-change-vs-ici-med/check.py) (pure Python stdlib, `CHECK_PASS max_diff=6.939e-18`)
- **Dataset:** Reused `S299R` (`s299r_supplement.csv`, SHA-256 verified, deduplicated on `(ind, sfromtot)`, cut strictly before each tag's first active sonar `CAS`/`HPS`/`MPS` for `P1` and `G1`–`G3`; credits Isojunno et al. 2021 / Sea Mammal Research Unit, St Andrews & FFI Norway).

## Plain-language summary

Within deduplicated pre-sonar `ExposureType == 'BP'` regular click trains (`RC`) in `S299R`, does signed net vertical displacement (`depth_last - depth_first`) correlate with `ICI_med` across deployment dates? Across `12` deployment dates (`15` tags, `3172` distinct trains), `P1` averages **`0.0243`** (`6/12` positive dates, exact two-sided `p_day = 0.7192`, 95% CI `[-0.0973, 0.1469]`). Guards: `G1` `-0.1068` (`U=12`, `p=0.3008`), `G2` `0.0177` (`U=12`, `p=0.8042`), `G3` `-0.0348` (`U=12`, `p=0.5649`), `G4` `-0.0247` (`U=12`, `p=0.6533`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Deployment dates | Tags | Trains | `mean_stat` (Spearman rho) | Exact `p_day` | Pos dates | 95% day-boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (Deduplicated pre-sonar `BP` `RC` trains) | 12 | 15 | 3172 | `0.0243` | `0.7192` | `6/12` | `[-0.0973, 0.1469]` |
| **`G1`** (Deep subset `depth_first >= 200 m`) | 12 | 14 | 2017 | `-0.1068` | `0.3008` | `6/12` | `[-0.2921, 0.0639]` |
| **`G2`** (Strictly before first `NS` ship approach) | 12 | 15 | 2328 | `0.0177` | `0.8042` | `7/12` | `[-0.1154, 0.1530]` |
| **`G3`** (Foraging state `state == 3`) | 12 | 15 | 1980 | `-0.0348` | `0.5649` | `6/12` | `[-0.1488, 0.0799]` |
| **`G4`** (All deduplicated `ExposureType == BP` rows) | 12 | 15 | 5141 | `-0.0247` | `0.6533` | `5/12` | `[-0.1267, 0.0764]` |

## Strongest limitation & next decisive test

- **Strongest limitation:** Reused Norwegian `S299R` dataset (`<= 12` deployment dates); `ExposureType == 'BP'` is a source recording label, and train-level summaries cannot resolve within-train click-by-click dynamics.
- **Next decisive test:** Replicate on an independent multi-region DTAG dataset with synchronized high-rate kinematics and acoustics.



**Focal-label limit:** `673` of the `3,172` trains have `Focal = False`; this represents sound recorded alongside wearer movement, and the focal-only subset yields `+0.0208` (`p = 0.7715`).

*Added 2 January 2027 by @sergey-nechaev ([#5512](https://github.com/DenisSergeevitch/whales2human/pull/5512)):* `Focal = FALSE` is no such limit. It stands on every row of `sw17_182a` and `sw17_186a`, the second whales of their pairs, because the ship approached their partners. It does not say whose clicks a train holds, so the focal-only subset is the same test with two whales fewer ([T-5512](../../experiments/norway-trains/README.md)).

## Reproduction

```bash
python3 -I experiments/s299r-rc-depth-change-vs-ici-med/score.py --self-test
python3 -I experiments/s299r-rc-depth-change-vs-ici-med/score.py --data-dir "$D" --json-out "$D/t4455.json"
python3 -I experiments/s299r-rc-depth-change-vs-ici-med/check.py --data-dir "$D" --score-json "$D/t4455.json"
```
