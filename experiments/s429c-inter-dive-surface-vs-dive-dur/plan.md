# Plan · Acoustic dive duration vs. subsequent inter-dive recovery gap (`S429C`)

- **Stage:** Stage 3 (individual foraging-dive recovery dynamics; zero listener or social-call claim; reused recordings).
- **Closest prior results & shared recordings:** Extends `T-2973` (dive duration vs. bottom click pace) and `T-3524` (within-tag dive-to-dive forecasting on `S429C`, which showed bounded rank correlation `Spearman rho` avoids OLS blow-up on narrow-variance tags). Reuses the `118` listed tags of `S429C` (`clall.txt` + `ListOfTagsUsed.txt`, credit: Tiago A. Marques' supplement and the original multi-site tag teams, including the Dominica Sperm Whale Project). Distinguishing observation: whether longer acoustic foraging dives (`dive_dur`) systematically predict longer subsequent inter-dive silent/surface gaps (`surf_gap`, `rho > 0`, consistent with oxygen/aerobic recovery scaling) or are uncoupled (`rho <= 0`, consistent with foraging largely within the aerobic dive limit).

## Datasets & SHA-256 locks

1. `clall.txt`: `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`
2. `ListOfTagsUsed.txt`: `4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6` (`118` listed tags across 7 regions; excludes 32 unlisted sonar-exposed tags).

## Primary estimand (`P1`)

- Keep clicks belonging to the `118` listed tags with finite `sss` and `z`, sorted by `sss`.
- Split each tag's clicks into dives whenever consecutive `dt > 120.0 s`.
- Identify consecutive dive pairs `(k, k+1)` where BOTH dives satisfy `max_dive_z >= 200.0 m`, acoustic duration `dive_dur = t_last - t_first >= 300.0 s`, and `>= 30` clicks, and the intervening silent/surface gap satisfies `120.0 < surf_gap <= 3600.0 s` (`surf_gap = t_first_{k+1} - t_last_k`).
- Within each qualifying tag (`>= 6` qualifying dive pairs), compute Spearman rank correlation `rho(dive_dur_k, surf_gap_k)`.
- Average `rho` equally across qualifying tags (`mean_stat`), with a two-sided tag-level sign-flip permutation test (`10,000` draws, seed `20261226`) and 95% bootstrap CI (`5,000` draws, seed `20261226`).

## Pre-registered guards

- `G1`: Within-tag log-log OLS slope `ln(surf_gap) ~ 1 + ln(dive_dur)` on the same qualifying pairs.
- `G2`: Recording-day clustering (`day_id = tag[:-1]` stripping trailing alphabetic deployment letter) on `P1` Spearman `rho` values.
- `G3`: Tighter surface-recovery window `300.0 <= surf_gap <= 1800.0 s` (excluding brief `< 5 min` silent gaps and extended `> 30 min` surface resting).
- `G4`: Very deep dives only (`max_dive_z >= 400.0 m` on dive `k`).

## Pre-registered decision rule

- **`SUPPORTED`** only if `P1` has `p_tag < 0.01`, AND `G1`, `G2` (`p_day < 0.01`), `G3`, and `G4` all preserve the same sign with `p < 0.01`.
- **`NOT_SUPPORTED`** otherwise.
