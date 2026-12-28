# Plan · Consecutive deep-dive acoustic duration autocorrelation (`S429C`)

- **Stage:** Stage 3 (individual foraging bout persistence; zero listener or social-call claim; reused recordings).
- **Closest prior results & shared recordings:** Temporal companion to `s429c-dive-depth-sequence-autocorr` and `T-3621` (dive duration vs. inter-dive recovery gap) on `S429C` (`clall.txt` + `ListOfTagsUsed.txt`, credit: Tiago A. Marques' supplement and the original multi-site tag teams, including the Dominica Sperm Whale Project). Distinguishing observation: whether acoustic dive duration persists across consecutive deep dives (`Spearman rho(dive_dur_k, dive_dur_{k+1}) > 0`, even after residualizing for `max_dive_z` in `G4`) or fluctuates independently/alternates (`<= 0`).

## Datasets & SHA-256 locks

1. `clall.txt`: `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`
2. `ListOfTagsUsed.txt`: `4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6` (`118` listed tags across 7 regions; excludes 32 unlisted sonar-exposed tags).

## Primary estimand (`P1`)

- Keep clicks belonging to the `118` listed tags with finite `sss` and `z`, sorted by `sss`.
- Split each tag's clicks into dives whenever consecutive `dt > 120.0 s`.
- Identify consecutive dive pairs `(k, k+1)` where BOTH dives satisfy `max_dive_z >= 200.0 m`, `dive_dur = t_last - t_first >= 300.0 s`, and `>= 30` clicks, and the intervening silent gap satisfies `120.0 < gap <= 3600.0 s`.
- Within each qualifying tag (`>= 6` qualifying consecutive dive pairs), compute Spearman rank correlation `rho(dive_dur_k, dive_dur_{k+1})`.
- Average `rho` equally across qualifying tags (`mean_stat`), with a two-sided tag-level sign-flip permutation test (`10,000` draws, seed `20261226`) and 95% bootstrap CI (`5,000` draws, seed `20261226`).

## Pre-registered guards

- `G1`: Lag-1 Pearson correlation `r(ln(dive_dur_k), ln(dive_dur_{k+1}))`.
- `G2`: Recording-day clustering (`day_id = tag[:-1]` stripping trailing alphabetic deployment letter) on `P1`.
- `G3`: Very deep dives only (`max_dive_z >= 400.0 m` on both dives in each pair).
- `G4`: Depth-residualized duration lag-1 Spearman `rho`: within each tag, linearly regress `ln(dive_dur) ~ 1 + ln(max_dive_z)` across all qualifying deep dives of that tag, then compute lag-1 Spearman `rho` of residuals across consecutive pairs.

## Pre-registered decision rule

- **`SUPPORTED`** only if `P1` has `p_tag < 0.01`, AND `G1`, `G2` (`p_day < 0.01`), `G3`, and `G4` all preserve the same sign with `p < 0.01`.
- **`NOT_SUPPORTED`** otherwise.
