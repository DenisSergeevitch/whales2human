# T-4451 · Body acceleration (odba_rms) vs. recorded peak level (zpeak0) in pre-sonar S299R RC trains

- **Verdict:** `NOT_SUPPORTED` (Stage 3; individual foraging biosonar/kinematics; zero listener or social-call claim; reused Norwegian DTAG recordings)
- **PR:** [#4451](https://github.com/DenisSergeevitch/whales2human/pull/4451)
- **Frozen plan:** [`experiments/s299r-rc-odba-vs-zpeak/plan.md`](../../experiments/s299r-rc-odba-vs-zpeak/plan.md) (committed in `0dd10ee916` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s299r-rc-odba-vs-zpeak/score.py) · [`check.py`](../../experiments/s299r-rc-odba-vs-zpeak/check.py) (pure Python stdlib, `CHECK_PASS max_diff=5.551e-17`)
- **Dataset:** Reused `S299R` (`s299r_supplement.csv`, SHA-256 verified, deduplicated on `(ind, sfromtot)`, cut strictly before each tag's first active sonar `CAS`/`HPS`/`MPS` for `P1` and `G1`–`G3`; credits Isojunno et al. 2021 / Sea Mammal Research Unit, St Andrews & FFI Norway).

## Plain-language summary

Within deduplicated pre-sonar `ExposureType == 'BP'` regular click trains (`RC`) in `S299R`, does body acceleration (`odba_rms`) correlate with recorded first-click level (`zpeak0`) across deployment dates? Across `12` deployment dates (`15` tags, `3172` distinct trains), `P1` averages **`-0.1326`** (`3/12` positive dates, exact two-sided `p_day = 0.0371`, 95% CI `[-0.2441, -0.0323]`). Guards: `G1` `-0.2268` (`U=12`, `p=0.0024`), `G2` `-0.1214` (`U=12`, `p=0.0703`), `G3` `-0.1808` (`U=12`, `p=0.0039`), `G4` `-0.1474` (`U=12`, `p=0.0034`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Deployment dates | Tags | Trains | `mean_stat` (Spearman rho) | Exact `p_day` | Pos dates | 95% day-boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (Deduplicated pre-sonar `BP` `RC` trains) | 12 | 15 | 3172 | `-0.1326` | `0.0371` | `3/12` | `[-0.2441, -0.0323]` |
| **`G1`** (Deep subset `depth_first >= 200 m`) | 12 | 14 | 2017 | `-0.2268` | `0.0024` | `1/12` | `[-0.3297, -0.1167]` |
| **`G2`** (Strictly before first `NS` ship approach) | 12 | 15 | 2328 | `-0.1214` | `0.0703` | `4/12` | `[-0.2348, -0.0133]` |
| **`G3`** (Foraging state `state == 3`) | 12 | 15 | 1980 | `-0.1808` | `0.0039` | `1/12` | `[-0.2917, -0.0810]` |
| **`G4`** (All deduplicated `ExposureType == BP` rows) | 12 | 15 | 5141 | `-0.1474` | `0.0034` | `2/12` | `[-0.2356, -0.0637]` |

## Strongest limitation & next decisive test

- **Strongest limitation:** Reused Norwegian `S299R` dataset (`<= 12` deployment dates); `ExposureType == 'BP'` is a source recording label, and train-level summaries cannot resolve within-train click-by-click dynamics.
- **Next decisive test:** Replicate on an independent multi-region DTAG dataset with synchronized high-rate kinematics and acoustics.



**Prior work & measurement limits:** This rank-correlation analysis tests the same `odba_rms` and `zpeak0` fields examined in [#2980](https://github.com/DenisSergeevitch/whales2human/pull/2980), adding a within-tag Spearman rank comparison grouped by deployment date. Note that the `3,172` included trains contain `673` marked `Focal = False` and `747` at or above the `187.9 dB` clipping threshold from `#2980`, limiting interpretation of recorded levels as the tag wearer's own unclipped output.

*Added 2 January 2027 by @sergey-nechaev ([#5512](https://github.com/DenisSergeevitch/whales2human/pull/5512)):* `Focal = FALSE` is no such limit, the clipping stays one. The mark stands on every row of `sw17_182a` and `sw17_186a`, the second whales of their pairs, because the ship approached their partners. It does not say whose clicks a train holds ([T-5512](../../experiments/norway-trains/README.md)).

## Reproduction

```bash
python3 -I experiments/s299r-rc-odba-vs-zpeak/score.py --self-test
python3 -I experiments/s299r-rc-odba-vs-zpeak/score.py --data-dir "$D" --json-out "$D/t4451.json"
python3 -I experiments/s299r-rc-odba-vs-zpeak/check.py --data-dir "$D" --score-json "$D/t4451.json"
```
