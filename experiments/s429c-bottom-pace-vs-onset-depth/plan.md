# Plan · Descent click-onset depth forecasting maximum dive depth (`S429C`)

- **Stage:** Stage 3 (individual foraging dive planning/mechanics; zero listener or social-call claim; reused recordings).
- **Closest prior results & shared recordings:** Extends `T-2978` (ascent vs. descent click-onset/offset depth) and `T-2973` (dive duration vs. bottom click pace) on the same `118` listed tags of `S429C` (`clall.txt` + `ListOfTagsUsed.txt`, credit: Tiago A. Marques' supplement and the original multi-site tag teams, including the Dominica Sperm Whale Project). Distinguishing observation: if a whale initiates usual clicking at a fixed physiological/buoyancy depth threshold independent of target foraging depth, within-whale `slope(max_dive_z ~ z_first)` should be near zero; if whales delay clicking on descent when targeting deeper prey layers (or click shallower when foraging shallow), `slope > 0` across whales and recording days.

## Datasets & SHA-256 locks

1. `clall.txt`: `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`
2. `ListOfTagsUsed.txt`: `4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6` (`118` listed tags across 7 regions; excludes 32 unlisted sonar-exposed tags).

## Primary estimand (`P1`)

- Keep clicks belonging to the `118` listed tags with finite `sss` and `z`, sorted by `sss`.
- Split each tag's clicks into dives whenever consecutive `dt > 120.0 s`.
- Keep deep dives with `max_dive_z >= 200.0 m`, `t_last - t_first >= 300.0 s`, `>= 30` clicks, and `z_first < max_dive_z`.
- Within each qualifying tag (`>= 6` qualifying dives and `var(z_first) > 1e-12`), fit simple OLS `max_dive_z ~ 1 + z_first` and extract the dimensionless slope `beta` (m/m).
- Average `beta` equally across tags (`mean_beta`), with a two-sided tag-level sign-flip permutation test (`10,000` draws, seed `20261226`) and 95% bootstrap CI (`5,000` draws, seed `20261226`).

## Pre-registered guards

- `G1` (secondary mechanistic check): Within-tag partial OLS `mean_ln_ici_bot ~ 1 + z_first_km + max_dive_z_km`, where bottom-phase ICIs are consecutive click intervals `0.2 <= dt <= 2.0 s` with both clicks at `z >= 0.70 * max_dive_z` (`>= 10` valid bottom ICIs per dive, `>= 6` dives per tag).
- `G2`: Within-tag Spearman rank correlation `rho(z_first, max_dive_z)` on the same qualifying tags (`>= 6` dives).
- `G3`: Recording-day clustering (`day_id = tag[:-1]` stripping trailing alphabetic deployment letter) on `P1` slopes.
- `G4`: Drop each tag's final dive (requiring `>= 6` remaining dives) to guard against tag detachment.

## Pre-registered decision rule

- **`SUPPORTED`** only if `P1` has `p_tag < 0.01`, AND `G2` (Spearman `rho`), `G3` (`p_day < 0.01`), and `G4` (drop final dive) all preserve the same sign with `p < 0.01`. (`G1` is reported as a pre-registered secondary mechanistic check.)
- **`NOT_SUPPORTED`** otherwise.
