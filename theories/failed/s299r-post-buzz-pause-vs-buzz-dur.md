# T-2981 · Foraging buzz duration vs. recorded post-buzz pause duration (`>= 1 s`) is undecided on `S299R` (`NOT_SUPPORTED` by frozen rule)

- **Verdict:** `NOT_SUPPORTED` by frozen rule — **undecided / underpowered, not a demonstrated null** (Stage 3; zero listener claim; restricted to recorded pauses `>= 1.0 s`, which excludes `518/893` pre-sonar buzzes)
- **PR:** [#2981](https://github.com/DenisSergeevitch/whales2human/pull/2981)
- **Frozen plan:** [`experiments/s299r-post-buzz-pause-vs-buzz-dur/plan.md`](../../experiments/s299r-post-buzz-pause-vs-buzz-dur/plan.md)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s299r-post-buzz-pause-vs-buzz-dur/score.py) · [`check.py`](../../experiments/s299r-post-buzz-pause-vs-buzz-dur/check.py) (pure Python stdlib, max diff `6.467e-15`)
- **Dataset:** `S299R` (`s299r_supplement.csv`, strictly pre-exposure deduplicated baseline `Focal == TRUE`, `ExposureType == BP`, `label == BUZZ`, `pausedur > 0`, `7` qualifying day-clusters, `365` buzzes; SHA-256 verified at runtime; Isojunno et al. / 3S northern Norway DTAG archive cited in [`SOURCES.md`](../../SOURCES.md))

*Added 2 January 2027 by @sergey-nechaev ([#5512](https://github.com/DenisSergeevitch/whales2human/pull/5512)):* `Focal == TRUE` leaves out two whales, `sw17_182a` and `sw17_186a`, but the mark does not say whose clicks a train holds. With all 15 whales the slope is −0.34 (p .016, 425 buzzes of 9 whales) in place of −0.02 (p .92, 365 of 7), and the frozen rule gives `INCONCLUSIVE`. In 11 of 20 copies that read these two and lack two *others* it does so too. That fits the “undecided” above ([T-5512](../../experiments/norway-trains/README.md)).

## Plain-language summary

Prior tracks `T-590` and `T-1400` already modelled post-buzz pauses with log buzz duration among the predictors (`T-1400` on Norwegian tags). Here we tested whether buzz duration (`ln(duration)`) predicts the length of recorded post-buzz silent pauses (`pausedur > 0`, where the shortest recorded pause is `1.0 s`) in `S299R` before the first sonar. Across the `7` qualifying day-clusters (`365` buzzes with `pausedur >= 1.0 s`), after controlling for depth (`depth_km`), vertical speed (`vspeed_mean`), body pitch (`pitch_mean`), and dynamic body acceleration (`odba_rms`), the partial elasticity is **`b_cluster = -0.0201`** (`2/7` clusters positive, exact `2^7` `p_cluster = 0.9219`, `500`-shift `p_shift = 0.9042`, 95% cluster-bootstrap CI **`[-0.4956, +0.4667]`**). Similar estimates appear in `G1` (`depth_first >= 200 m`, only `4` clusters: `+0.1093`, `p_cluster = 0.7500`), `G2` (`pausedur <= 60.0 s`: `+0.0113`, `p_cluster = 0.9375`), `G3` (bivariate: `-0.2800`, `p_cluster = 0.2969`), and `G4` (all-`BP`: `+0.0006`, `p_cluster = 1.0000`). **Two major caveats limit this result to undecided rather than a demonstrated null:** (1) the CI `[-0.50, +0.47]` is far wider than the frozen `0.10` effect threshold (and `G1` has only `4` clusters, where the smallest possible two-sided `2^4` sign-flip `p` is `0.125 > 0.05`, so `G1` could never pass); and (2) `pausedur > 0` excludes `518` of `893` otherwise eligible pre-sonar buzzes (`305` of `670` on the `7` scored days), and an exploratory check on pause occurrence (`pausedur > 0` vs. zero/unrecorded) shows longer buzzes are followed by a recorded pause more often on all `7/7` days (`+0.12` per log unit, sign-flip `p = 0.016`, circular shift `p = 0.12`).

## Observed results vs. guards

All rows are deduplicated on `(ind, sfromtot)` (keeping first), restricted to `Focal == TRUE`, `ExposureType == BP`, `label == BUZZ`, `duration > 0`, `pausedur > 0`, and (except `G4`) cut strictly before each tag's first `CAS`/`HPS`/`MPS` sonar row.

| Spec | Model & cohort | Clusters | Buzzes | `b_cluster` | `p_cluster` | `p_shift` | Pos clusters | 95% boot CI |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1` (primary)** | Partial OLS (given depth, vspeed, pitch, ODBA), pre-exposure | 7 | 365 | `-0.0201` | `0.9219` | `0.9042` | `2/7` | `[-0.4956, +0.4667]` |
| **`G1` (deep >= 200 m)** | Partial OLS, pre-exposure, `depth_first >= 200 m` | 4 | 277 | `+0.1093` | `0.7500` | `0.5689` | `2/4` | `[-0.3646, +0.6251]` |
| **`G2` (pause <= 60 s)** | Partial OLS, pre-exposure, `pausedur <= 60.0 s` | 7 | 355 | `+0.0113` | `0.9375` | `0.9481` | `2/7` | `[-0.3810, +0.4442]` |
| **`G3` (bivariate)** | Bivariate `ln(pausedur) ~ ln(duration)`, pre-exposure | 7 | 365 | `-0.2800` | `0.2969` | `0.0399` | `2/7` | `[-0.7051, +0.1986]` |
| **`G4` (all-`BP`)** | Partial OLS, all deduplicated `BP` buzzes | 8 | 566 | `+0.0006` | `1.0000` | `0.9980` | `3/8` | `[-0.2576, +0.3583]` |

### Excluded Zero/Unrecorded Pauses Per Day & Exploratory Occurrence Check (Added 2026-12-25 After Review)

The frozen filter `pausedur > 0` retains only recorded pauses of **`>= 1.0 s`** and excludes **`518` of `893`** otherwise eligible pre-sonar buzzes (`305` of `670` on the `7` scored days):

| Day-Cluster | Eligible Pre-Sonar Buzzes | Kept (`pausedur >= 1.0 s`) | Excluded (`pausedur == 0` / `NA`) | Scored in `P1` (`>= 10` kept) |
| --- | ---: | ---: | ---: | :---: |
| `sw16_126` | 27 | 0 | 27 | No |
| `sw16_130` | 46 | 1 | 45 | No |
| `sw16_131` | 40 | 0 | 40 | No |
| `sw16_134` | 86 | 24 | 62 | Yes |
| `sw16_135` | 67 | 9 | 58 | No |
| `sw16_136` | 43 | 0 | 43 | No |
| `sw17_180` | 38 | 30 | 8 | Yes |
| `sw17_182` | 48 | 17 | 31 | Yes |
| `sw17_184` | 69 | 29 | 40 | Yes |
| `sw17_186` | 180 | 80 | 100 | Yes |
| `sw17_188` | 104 | 81 | 23 | Yes |
| `sw17_191` | 145 | 104 | 41 | Yes |
| **All 12 days** | **893** | **375** | **518** | — |
| **Scored 7 days** | **670** | **365** | **305** | **7** |

*Exploratory post hoc check (from maintainer review):* Modelling whether a buzz is followed by a recorded pause (`pausedur > 0` vs. zero/unrecorded) with the same covariates gives a positive slope on all `7/7` scored days (`+0.12` per log unit of buzz duration, sign-flip `p = 0.016`, circular shift `p = 0.12`). This is an exploratory lead only, showing why the `P1` claim must be restricted to conditional pause lengths `>= 1.0 s`.

## Strongest limitation & next decisive test

- **Strongest limitation:** The test is **undecided rather than a demonstrated null**: with only `7` scored days (`365` buzzes with `pausedur >= 1.0 s`), the 95% CI (`[-0.50, +0.47]`) spans effects nearly 5x the frozen `0.10` threshold; `G1` has only `4` days (minimum possible `2^4` two-sided `p = 0.125 > 0.05`, so it could never pass); and `518/893` buzzes with zero/unrecorded pauses are excluded.
- **Next decisive test:** Pre-register a two-part (hurdle) or zero-inclusive model across a larger multi-region buzz archive (building on `T-590` and `T-1400`) testing both pause occurrence (`>= 1 s`) and conditional pause length with kinematic jerk capture markers.

## Reproduction

```bash
python experiments/s299r-post-buzz-pause-vs-buzz-dur/score.py --self-test
python experiments/s299r-post-buzz-pause-vs-buzz-dur/score.py --data-dir /path/to/s299r --json-out t2981.json
python experiments/s299r-post-buzz-pause-vs-buzz-dur/check.py --data-dir /path/to/s299r --score-json t2981.json
```
