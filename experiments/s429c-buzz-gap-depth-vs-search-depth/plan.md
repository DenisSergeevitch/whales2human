# Plan · Depth of mid-dive `5–20 s` silent gaps vs. dive mean click depth (`S429C`)

- **Stage:** Stage 3 (individual foraging depth stratification; zero listener or social-call claim; reused recordings).
- **Closest prior results & shared recordings:** Direct follow-up to `T-3519` (which showed mid-dive gaps in `clall.txt` behave differently from `S299R` non-buzz pauses because `clall.txt` omits foraging buzzes, which appear as `~5–20 s` gaps between usual clicks). Reuses the `118` listed tags of `S429C` (`clall.txt` + `ListOfTagsUsed.txt`, credit: Tiago A. Marques' supplement and the original multi-site tag teams, including the Dominica Sperm Whale Project). Distinguishing observation: within deep foraging dives (`max_dive_z >= 200 m`), do mid-dive `5–20 s` gaps occur systematically **deeper** than the dive's overall usual-click mean depth (`d_z = mean(z_gap_mid) - mean(z_all) > 0`, consistent with buzzes/prey capture concentrated in the deepest layer of the dive) or shallower/uniform (`d_z <= 0`)?

## Datasets & SHA-256 locks

1. `clall.txt`: `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`
2. `ListOfTagsUsed.txt`: `4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6` (`118` listed tags across 7 regions; excludes 32 unlisted sonar-exposed tags).

## Primary estimand (`P1`)

- Keep clicks belonging to the `118` listed tags with finite `sss` and `z`, sorted by `sss`.
- Split each tag's clicks into dives wherever consecutive `dt > 120.0 s`.
- Keep deep dives with `max_dive_z >= 200.0 m`, acoustic duration `t_last - t_first >= 300.0 s`, and `>= 30` clicks.
- Within each qualifying dive, identify mid-dive silent gaps `5.0 < dt <= 20.0 s` between consecutive clicks `(i, i+1)`, and define each gap's midpoint depth `z_gap = 0.5 * (z_i + z_{i+1})`.
- Keep dives with `>= 2` such gaps and compute `d_z = mean(z_gap) - mean(z_all_clicks_in_dive)` (meters).
- Average `d_z` equally across qualifying dives within each tag (`>= 3` qualifying dives per tag), then equally across tags (`mean_dz`).
- Inference: two-sided tag-level sign-flip permutation test (`10,000` draws, seed `20261226`) and 95% bootstrap CI (`5,000` draws, seed `20261226`).

## Pre-registered guards

- `G1`: Very deep dives only (`max_dive_z >= 400.0 m`).
- `G2`: Recording-day clustering (`day_id = tag[:-1]` stripping trailing alphabetic deployment letter) on `P1` tag means.
- `G3`: Narrower buzz-duration gap window `7.0 <= dt <= 15.0 s`.
- `G4`: Normalized relative-depth offset `d_rel = (mean(z_gap) - mean(z_all)) / max_dive_z` (dimensionless, controlling for regional depth differences).

## Pre-registered decision rule

- **`SUPPORTED`** only if `P1` has `p_tag < 0.01`, AND `G1`, `G2` (`p_day < 0.01`), `G3`, and `G4` all preserve the same sign with `p < 0.01`.
- **`NOT_SUPPORTED`** otherwise.
