# T-4453 · Fluke stroke rate vs. recorded peak level (zpeak0) in pre-sonar S299R RC trains

- **Verdict:** `NOT_SUPPORTED` (Stage 3; individual foraging biosonar/kinematics; zero listener or social-call claim; reused Norwegian DTAG recordings)
- **PR:** [#4453](https://github.com/DenisSergeevitch/whales2human/pull/4453)
- **Frozen plan:** [`experiments/s299r-rc-fluke-rate-vs-zpeak/plan.md`](../../experiments/s299r-rc-fluke-rate-vs-zpeak/plan.md) (committed in `a048c55b54` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s299r-rc-fluke-rate-vs-zpeak/score.py) · [`check.py`](../../experiments/s299r-rc-fluke-rate-vs-zpeak/check.py) (pure Python stdlib, `CHECK_PASS max_diff=3.469e-18`)
- **Dataset:** Reused `S299R` (`s299r_supplement.csv`, SHA-256 verified, deduplicated on `(ind, sfromtot)`, cut strictly before each tag's first active sonar `CAS`/`HPS`/`MPS` for `P1` and `G1`–`G3`; credits Isojunno et al. 2021 / Sea Mammal Research Unit, St Andrews & FFI Norway).

## Plain-language summary

Within deduplicated pre-sonar `ExposureType == 'BP'` regular click trains (`RC`) in `S299R`, does fluke stroke rate (`fluken / duration`) correlate with recorded `zpeak0` across deployment dates? Across `12` deployment dates (`15` tags, `3172` distinct trains), `P1` averages **`-0.0099`** (`5/12` positive dates, exact two-sided `p_day = 0.6382`, 95% CI `[-0.0459, 0.0306]`). Guards: `G1` `-0.0139` (`U=12`, `p=0.8027`), `G2` `-0.0051` (`U=12`, `p=0.8501`), `G3` `-0.0027` (`U=12`, `p=0.9385`), `G4` `-0.0073` (`U=12`, `p=0.7905`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Deployment dates | Tags | Trains | `mean_stat` (Spearman rho) | Exact `p_day` | Pos dates | 95% day-boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (Deduplicated pre-sonar `BP` `RC` trains) | 12 | 15 | 3172 | `-0.0099` | `0.6382` | `5/12` | `[-0.0459, 0.0306]` |
| **`G1`** (Deep subset `depth_first >= 200 m`) | 12 | 14 | 2017 | `-0.0139` | `0.8027` | `6/12` | `[-0.1242, 0.0834]` |
| **`G2`** (Strictly before first `NS` ship approach) | 12 | 15 | 2328 | `-0.0051` | `0.8501` | `4/12` | `[-0.0473, 0.0448]` |
| **`G3`** (Foraging state `state == 3`) | 12 | 15 | 1980 | `-0.0027` | `0.9385` | `6/12` | `[-0.0684, 0.0630]` |
| **`G4`** (All deduplicated `ExposureType == BP` rows) | 12 | 15 | 5144 | `-0.0073` | `0.7905` | `6/12` | `[-0.0545, 0.0452]` |

## Strongest limitation & next decisive test

- **Strongest limitation:** Reused Norwegian `S299R` dataset (`<= 12` deployment dates); `ExposureType == 'BP'` is a source recording label, and train-level summaries cannot resolve within-train click-by-click dynamics.
- **Next decisive test:** Replicate on an independent multi-region DTAG dataset with synchronized high-rate kinematics and acoustics.

## Reproduction

```bash
python3 -I experiments/s299r-rc-fluke-rate-vs-zpeak/score.py --self-test
python3 -I experiments/s299r-rc-fluke-rate-vs-zpeak/score.py --data-dir "$D" --json-out "$D/t4453.json"
python3 -I experiments/s299r-rc-fluke-rate-vs-zpeak/check.py --data-dir "$D" --score-json "$D/t4453.json"
```
