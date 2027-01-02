# T-4454 · High-band ambient noise (rms2_25) vs. median click interval (ICI_med) in pre-sonar S299R RC trains

- **Verdict:** `NOT_SUPPORTED` (Stage 3; individual foraging biosonar/kinematics; zero listener or social-call claim; reused Norwegian DTAG recordings)
- **PR:** [#4454](https://github.com/DenisSergeevitch/whales2human/pull/4454)
- **Frozen plan:** [`experiments/s299r-rc-rms2-noise-vs-ici-med/plan.md`](../../experiments/s299r-rc-rms2-noise-vs-ici-med/plan.md) (committed in `7357eafdb1` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s299r-rc-rms2-noise-vs-ici-med/score.py) · [`check.py`](../../experiments/s299r-rc-rms2-noise-vs-ici-med/check.py) (pure Python stdlib, `CHECK_PASS max_diff=1.388e-17`)
- **Dataset:** Reused `S299R` (`s299r_supplement.csv`, SHA-256 verified, deduplicated on `(ind, sfromtot)`, cut strictly before each tag's first active sonar `CAS`/`HPS`/`MPS` for `P1` and `G1`–`G3`; credits Isojunno et al. 2021 / Sea Mammal Research Unit, St Andrews & FFI Norway).

## Plain-language summary

Within deduplicated pre-sonar `ExposureType == 'BP'` regular click trains (`RC`) in `S299R`, does 2–25 kHz ambient noise (`rms2_25`) correlate with `ICI_med` across deployment dates? Across `12` deployment dates (`15` tags, `3172` distinct trains), `P1` averages **`-0.1096`** (`2/12` positive dates, exact two-sided `p_day = 0.0078`, 95% CI `[-0.1682, -0.0475]`). Guards: `G1` `-0.1441` (`U=12`, `p=0.0923`), `G2` `-0.0989` (`U=12`, `p=0.0293`), `G3` `-0.0838` (`U=12`, `p=0.0059`), `G4` `-0.1012` (`U=12`, `p=0.0122`). Outcome: **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Deployment dates | Tags | Trains | `mean_stat` (Spearman rho) | Exact `p_day` | Pos dates | 95% day-boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (Deduplicated pre-sonar `BP` `RC` trains) | 12 | 15 | 3172 | `-0.1096` | `0.0078` | `2/12` | `[-0.1682, -0.0475]` |
| **`G1`** (Deep subset `depth_first >= 200 m`) | 12 | 14 | 2017 | `-0.1441` | `0.0923` | `3/12` | `[-0.2953, -0.0004]` |
| **`G2`** (Strictly before first `NS` ship approach) | 12 | 15 | 2328 | `-0.0989` | `0.0293` | `3/12` | `[-0.1703, -0.0210]` |
| **`G3`** (Foraging state `state == 3`) | 12 | 15 | 1980 | `-0.0838` | `0.0059` | `3/12` | `[-0.1298, -0.0386]` |
| **`G4`** (All deduplicated `ExposureType == BP` rows) | 12 | 15 | 5144 | `-0.1012` | `0.0122` | `3/12` | `[-0.1558, -0.0401]` |

## Strongest limitation & next decisive test

- **Strongest limitation:** Reused Norwegian `S299R` dataset (`<= 12` deployment dates); `ExposureType == 'BP'` is a source recording label, and train-level summaries cannot resolve within-train click-by-click dynamics.
- **Next decisive test:** Replicate on an independent multi-region DTAG dataset with synchronized high-rate kinematics and acoustics.



**Recording-level & focal-only sensitivity:** Because `673` of the `3,172` trains have `Focal = False`, the planned result is a recording-level association. Restricting to the `2,499` focal trains across `13` tags gives `-0.0872` (`p = 0.0347`), also missing the `0.01` threshold.

*Added 2 January 2027 by @sergey-nechaev ([#5512](https://github.com/DenisSergeevitch/whales2human/pull/5512)):* `Focal = FALSE` is no such limit. It stands on every row of `sw17_182a` and `sw17_186a`, the second whales of their pairs, because the ship approached their partners. It does not say whose clicks a train holds, so the focal-only subset is the same test with two whales fewer ([T-5512](../../experiments/norway-trains/README.md)).

## Reproduction

```bash
python3 -I experiments/s299r-rc-rms2-noise-vs-ici-med/score.py --self-test
python3 -I experiments/s299r-rc-rms2-noise-vs-ici-med/score.py --data-dir "$D" --json-out "$D/t4454.json"
python3 -I experiments/s299r-rc-rms2-noise-vs-ici-med/check.py --data-dir "$D" --score-json "$D/t4454.json"
```
