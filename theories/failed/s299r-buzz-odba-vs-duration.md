# T-4458 · Buzz body acceleration (odba_rms) vs. buzz duration in pre-sonar S299R

- **Verdict:** `NOT_SUPPORTED` (Stage 3; individual foraging biosonar/kinematics; zero listener or social-call claim; reused Norwegian DTAG recordings)
- **PR:** [#4458](https://github.com/DenisSergeevitch/whales2human/pull/4458)
- **Frozen plan:** [`experiments/s299r-buzz-odba-vs-duration/plan.md`](../../experiments/s299r-buzz-odba-vs-duration/plan.md) (committed in `1144a8b6cb` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s299r-buzz-odba-vs-duration/score.py) · [`check.py`](../../experiments/s299r-buzz-odba-vs-duration/check.py) (pure Python stdlib, `CHECK_PASS max_diff=5.551e-17`)
- **Dataset:** Reused `S299R` (`s299r_supplement.csv`, SHA-256 verified, deduplicated on `(ind, sfromtot)`, cut strictly before each tag's first active sonar `CAS`/`HPS`/`MPS` for `P1` and `G1`–`G3`; credits Isojunno et al. 2021 / Sea Mammal Research Unit, St Andrews & FFI Norway).

## Plain-language summary

Within deduplicated pre-sonar `ExposureType == 'BP'` foraging buzzes (`BUZZ`) in `S299R`, does body acceleration (`odba_rms`) correlate with buzz `duration` across deployment dates? Across `12` deployment dates (`15` tags, `1074` distinct trains), `P1` averages **`0.2137`** (`10/12` positive dates, exact two-sided `p_day = 0.0049`, 95% CI `[0.1002, 0.3332]`). Guards: `G1` `0.0842` (`U=12`, `p=0.3018`), `G2` `0.2399` (`U=12`, `p=0.0039`), `G3` `0.2548` (`U=12`, `p=0.0005`), `G4` `0.3101` (`U=12`, `p=0.0024`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Deployment dates | Tags | Trains | `mean_stat` (Spearman rho) | Exact `p_day` | Pos dates | 95% day-boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (Deduplicated pre-sonar `BP` `BUZZ` trains) | 12 | 15 | 1074 | `0.2137` | `0.0049` | `10/12` | `[0.1002, 0.3332]` |
| **`G1`** (Deep subset `depth_first >= 200 m`) | 12 | 14 | 815 | `0.0842` | `0.3018` | `8/12` | `[-0.0497, 0.2310]` |
| **`G2`** (Strictly before first `NS` ship approach) | 12 | 15 | 808 | `0.2399` | `0.0039` | `10/12` | `[0.1266, 0.3588]` |
| **`G3`** (Foraging state `state == 3`) | 12 | 15 | 731 | `0.2548` | `0.0005` | `12/12` | `[0.1532, 0.3679]` |
| **`G4`** (All deduplicated `ExposureType == BP` rows) | 12 | 15 | 1651 | `0.3101` | `0.0024` | `11/12` | `[0.1786, 0.4453]` |

## Strongest limitation & next decisive test

- **Strongest limitation:** Reused Norwegian `S299R` dataset (`<= 12` deployment dates); `ExposureType == 'BP'` is a source recording label, and train-level summaries cannot resolve within-train click-by-click dynamics.
- **Next decisive test:** Replicate on an independent multi-region DTAG dataset with synchronized high-rate kinematics and acoustics.



**Focal-label limit:** `181` of the `1,074` buzzes have `Focal = False`; this represents sound recorded alongside wearer movement, and the focal-only subset yields `+0.2116` (`p = 0.0088`). The deep subset misses the guard at `p = 0.3018`.

*Added 2 January 2027 by @sergey-nechaev ([#5512](https://github.com/DenisSergeevitch/whales2human/pull/5512)):* `Focal = FALSE` is no such limit. It stands on every row of `sw17_182a` and `sw17_186a`, the second whales of their pairs, because the ship approached their partners. It does not say whose clicks a buzz holds, so the focal-only subset is the same test with two whales fewer ([T-5512](../../experiments/norway-trains/README.md)).

## Reproduction

```bash
python3 -I experiments/s299r-buzz-odba-vs-duration/score.py --self-test
python3 -I experiments/s299r-buzz-odba-vs-duration/score.py --data-dir "$D" --json-out "$D/t4458.json"
python3 -I experiments/s299r-buzz-odba-vs-duration/check.py --data-dir "$D" --score-json "$D/t4458.json"
```
