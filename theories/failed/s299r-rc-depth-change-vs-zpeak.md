# T-4456 · Net vertical displacement (depth_last - depth_first) vs. zpeak0 in pre-sonar S299R RC trains

- **Verdict:** `NOT_SUPPORTED` (Stage 3; individual foraging biosonar/kinematics; zero listener or social-call claim; reused Norwegian DTAG recordings)
- **PR:** [#4456](https://github.com/DenisSergeevitch/whales2human/pull/4456)
- **Frozen plan:** [`experiments/s299r-rc-depth-change-vs-zpeak/plan.md`](../../experiments/s299r-rc-depth-change-vs-zpeak/plan.md) (committed in `82a465a4c4` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s299r-rc-depth-change-vs-zpeak/score.py) · [`check.py`](../../experiments/s299r-rc-depth-change-vs-zpeak/check.py) (pure Python stdlib, `CHECK_PASS max_diff=5.204e-18`)
- **Dataset:** Reused `S299R` (`s299r_supplement.csv`, SHA-256 verified, deduplicated on `(ind, sfromtot)`, cut strictly before each tag's first active sonar `CAS`/`HPS`/`MPS` for `P1` and `G1`–`G3`; credits Isojunno et al. 2021 / Sea Mammal Research Unit, St Andrews & FFI Norway).

## Plain-language summary

Within deduplicated pre-sonar `ExposureType == 'BP'` regular click trains (`RC`) in `S299R`, does signed net vertical displacement (`depth_last - depth_first`) correlate with recorded `zpeak0` across deployment dates? Across `12` deployment dates (`15` tags, `3172` distinct trains), `P1` averages **`-0.0096`** (`5/12` positive dates, exact two-sided `p_day = 0.7773`, 95% CI `[-0.0669, 0.0554]`). Guards: `G1` `-0.1236` (`U=12`, `p=0.0454`), `G2` `-0.0099` (`U=12`, `p=0.7319`), `G3` `-0.0096` (`U=12`, `p=0.8711`), `G4` `-0.0410` (`U=12`, `p=0.2251`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Deployment dates | Tags | Trains | `mean_stat` (Spearman rho) | Exact `p_day` | Pos dates | 95% day-boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (Deduplicated pre-sonar `BP` `RC` trains) | 12 | 15 | 3172 | `-0.0096` | `0.7773` | `5/12` | `[-0.0669, 0.0554]` |
| **`G1`** (Deep subset `depth_first >= 200 m`) | 12 | 14 | 2017 | `-0.1236` | `0.0454` | `4/12` | `[-0.2413, -0.0199]` |
| **`G2`** (Strictly before first `NS` ship approach) | 12 | 15 | 2328 | `-0.0099` | `0.7319` | `6/12` | `[-0.0648, 0.0432]` |
| **`G3`** (Foraging state `state == 3`) | 12 | 15 | 1980 | `-0.0096` | `0.8711` | `5/12` | `[-0.0863, 0.0889]` |
| **`G4`** (All deduplicated `ExposureType == BP` rows) | 12 | 15 | 5141 | `-0.0410` | `0.2251` | `4/12` | `[-0.1050, 0.0141]` |

## Strongest limitation & next decisive test

- **Strongest limitation:** Reused Norwegian `S299R` dataset (`<= 12` deployment dates); `ExposureType == 'BP'` is a source recording label, and train-level summaries cannot resolve within-train click-by-click dynamics.
- **Next decisive test:** Replicate on an independent multi-region DTAG dataset with synchronized high-rate kinematics and acoustics.



**Measurement limits:** The `3,172` included trains contain `673` marked `Focal = False` and `747` at or above the `187.9 dB` clipping threshold identified in [#2980](https://github.com/DenisSergeevitch/whales2human/pull/2980), limiting interpretation as the tag wearer's own unclipped output.

*Added 2 January 2027 by @sergey-nechaev ([#5512](https://github.com/DenisSergeevitch/whales2human/pull/5512)):* `Focal = FALSE` is no such limit, the clipping stays one. The mark stands on every row of `sw17_182a` and `sw17_186a`, the second whales of their pairs, because the ship approached their partners. It does not say whose clicks a train holds ([T-5512](../../experiments/norway-trains/README.md)).

## Reproduction

```bash
python3 -I experiments/s299r-rc-depth-change-vs-zpeak/score.py --self-test
python3 -I experiments/s299r-rc-depth-change-vs-zpeak/score.py --data-dir "$D" --json-out "$D/t4456.json"
python3 -I experiments/s299r-rc-depth-change-vs-zpeak/check.py --data-dir "$D" --score-json "$D/t4456.json"
```
