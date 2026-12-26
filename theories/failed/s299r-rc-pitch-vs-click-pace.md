# T-2979 · Independent effect of body pitch vs. vertical speed on regular click pace is not resolved in `S299R` (`NOT_SUPPORTED`)

- **Verdict:** `NOT_SUPPORTED` (Stage 3; zero listener claim — frozen partial OLS cannot separate `pitch_mean` from collinear `vspeed_mean`)
- **PR:** [#2979](https://github.com/DenisSergeevitch/whales2human/pull/2979)
- **Frozen plan:** [`experiments/s299r-rc-pitch-vs-click-pace/plan.md`](../../experiments/s299r-rc-pitch-vs-click-pace/plan.md)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s299r-rc-pitch-vs-click-pace/score.py) · [`check.py`](../../experiments/s299r-rc-pitch-vs-click-pace/check.py) (pure Python stdlib, max diff `2.998e-15`)
- **Dataset:** `S299R` (`s299r_supplement.csv`, strictly pre-exposure deduplicated baseline `Focal == TRUE`, `ExposureType == BP`, `label == RC`, `12` day-clusters, `2,905` trains; SHA-256 verified at runtime; Isojunno et al. / 3S northern Norway DTAG archive cited in [`SOURCES.md`](../../SOURCES.md))

## Plain-language summary

[T-2011](https://github.com/DenisSergeevitch/whales2human/pull/2011) previously compared body pitch with median click gap on this same `S299R` table before the first sonar (`+8.0%` from level to straight up, `-2.7%` to `+19.8%`). Here we added a day-clustered partial OLS model controlling simultaneously for depth (`depth_km`), vertical speed (`vspeed_mean`), dynamic body acceleration (`odba_rms`), and train duration (`ln(duration)`). In the unadjusted bivariate regression (`G2`), nose-up pitch trends positively (`+0.0974`, `9/12` clusters positive, `p_cluster = 0.0894`, `p_shift = 0.0100`), whereas the full frozen partial model (`P1`) yields **`b_cluster = -0.1283`** (`3/12` positive, exact `2^12` `p_cluster = 0.2485`, `500`-shift `p_shift = 0.1058`, 95% CI `[-0.3221, +0.0696]`), with similar nulls in deep foraging (`G1`: `-0.0889`, `p_cluster = 0.4814`) and all-`BP` rows (`G3`: `-0.0587`, `p_cluster = 0.5454`). Crucially, post hoc subset fits show this is **not** depth confounding — adding depth alone *strengthens* the pitch slope to `+0.151` (`11/12`, `p = 0.016`), and adding depth, ODBA, and duration gives `+0.109` (`11/12`, `p = 0.033`). Only adding `vspeed_mean` (which correlates `-0.79` to `-0.99` with `pitch_mean` in every cluster, median VIF `~10`) removes the slope, meaning `P1` **cannot separate pitch from vertical speed**.

## Observed results vs. guards

All rows are deduplicated on `(ind, sfromtot)` (keeping first), restricted to `Focal == TRUE`, `ExposureType == BP`, `label == RC`, and (except `G3`) cut strictly before each tag's first `CAS`/`HPS`/`MPS` sonar row. Day-clusters group concurrent same-day tags by `ind[:8]`.

| Spec | Model & cohort | Clusters | Trains | `b_cluster` | `p_cluster` | `p_shift` | Pos clusters | 95% boot CI |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1` (primary)** | Partial OLS (given depth, vspeed, ODBA, ln dur), pre-exposure | 12 | 2,905 | `-0.1283` | `0.2485` | `0.1058` | `3/12` | `[-0.3221, +0.0696]` |
| **`G1` (deep >= 200 m)** | Partial OLS, pre-exposure, `depth_mean >= 200 m` | 11 | 1,752 | `-0.0889` | `0.4814` | `0.6367` | `5/11` | `[-0.3218, +0.1451]` |
| **`G2` (bivariate)** | Bivariate `ln(ICI_med) ~ pitch_mean`, pre-exposure | 12 | 2,905 | `+0.0974` | `0.0894` | `0.0100` | `9/12` | `[-0.0022, +0.1896]` |
| **`G3` (all-`BP`)** | Partial OLS, all deduplicated `BP` rows (incl. post-sonar `BP`) | 12 | 4,772 | `-0.0587` | `0.5454` | `0.3174` | `5/12` | `[-0.2313, +0.1233]` |

### Post-Hoc Collinearity Check (Added 2026-12-25 After Review)

*Chosen after seeing the frozen results above:* Refitting without `vspeed_mean` shows that depth does **not** confound the pitch-pace link:
- `ln(ICI_med) ~ pitch_mean + depth_km`: **`+0.151`** (`11/12` clusters positive, `p = 0.016`).
- `ln(ICI_med) ~ pitch_mean + depth_km + odba_rms + ln(duration)`: **`+0.109`** (`11/12` clusters positive, `p = 0.033`).
- Across every day-cluster, `corr(pitch_mean, vspeed_mean)` lies between `-0.79` and `-0.99` (median variance inflation factor `~10`). Thus `P1` fails because pitch and vertical speed are severely collinear, not because depth explains the association.

## Strongest limitation & next decisive test

- **Strongest limitation:** Severe collinearity between `pitch_mean` and `vspeed_mean` (`r = -0.79` to `-0.99`, median VIF `~10`) prevents `P1` from separating an independent posture effect from vertical swimming speed, and the wide 95% CI (`[-0.322, +0.070]`) leaves large negative slopes down to `-0.32` unresolved as well as small positive effects.
- **Next decisive test:** Test whether fine-scale click-level pitch changes during level bottom-phase searching (where `vspeed_mean` is near zero) predict instantaneous `ICI` changes using continuous high-rate DTAG PRH records (`S06`).

## Reproduction

```bash
python experiments/s299r-rc-pitch-vs-click-pace/score.py --self-test
python experiments/s299r-rc-pitch-vs-click-pace/score.py --data-dir /path/to/s299r --json-out t2979.json
python experiments/s299r-rc-pitch-vs-click-pace/check.py --data-dir /path/to/s299r --score-json t2979.json
```
