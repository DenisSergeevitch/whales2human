# Plan · Within-whale dive click count vs. maximum dive depth (`S429C`)

- **Stage:** Stage 3 (individual foraging click budget; zero listener or social-call claim; reused recordings).
- **Closest prior results & shared recordings:** Complements `T-1926` (`click-budget.md`), `T-2973` (dive duration vs. bottom click pace), and `T-3524` (onset depth vs. max dive depth) on `S429C` (`clall.txt` + `ListOfTagsUsed.txt`, credit: Tiago A. Marques' supplement and the original multi-site tag teams, including the Dominica Sperm Whale Project). Distinguishing observation: within an individual whale's deep foraging dives (`>= 6` dives/tag), do deeper dives produce more total usual clicks (`Spearman rho(max_dive_z, n_clicks) > 0`, longer transit/foraging budget) or fewer clicks (`< 0`, slower depth-linked ICI), and does depth still affect click count once acoustic dive duration is controlled (`G1`)?

## Datasets & SHA-256 locks

1. `clall.txt`: `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`
2. `ListOfTagsUsed.txt`: `4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6` (`118` listed tags across 7 regions; excludes 32 unlisted sonar-exposed tags).

## Primary estimand (`P1`)

- Keep clicks belonging to the `118` listed tags with finite `sss` and `z`, sorted by `sss`.
- Split each tag's clicks into dives whenever consecutive `dt > 120.0 s`.
- Keep deep dives with `max_dive_z >= 200.0 m`, acoustic duration `dive_dur = t_last - t_first >= 300.0 s`, and `n_clicks >= 30`.
- Within each qualifying tag (`>= 6` qualifying dives), compute Spearman rank correlation `rho(max_dive_z, n_clicks)`.
- Average `rho` equally across qualifying tags (`mean_stat`), with a two-sided tag-level sign-flip permutation test (`10,000` draws, seed `20261226`) and 95% bootstrap CI (`5,000` draws, seed `20261226`).

## Pre-registered guards

- `G1` (secondary mechanistic check): Within-tag partial OLS `ln(n_clicks) ~ 1 + ln(max_dive_z) + ln(dive_dur)` (isolating whether deeper dives emit more or fewer clicks *per unit time* once dive duration is held fixed).
- `G2`: Recording-day clustering (`day_id = tag[:-1]` stripping trailing alphabetic deployment letter) on `P1` Spearman `rho` values.
- `G3`: Very deep dives only (`max_dive_z >= 400.0 m`, requiring `>= 6` qualifying dives per tag).
- `G4`: Drop each tag's final dive (requiring `>= 6` remaining dives) to guard against tag detachment.

## Pre-registered decision rule

- **`SUPPORTED`** only if `P1` has `p_tag < 0.01`, AND `G2` (`p_day < 0.01`), `G3`, and `G4` all preserve the same sign with `p < 0.01`. (`G1` is reported as a pre-registered secondary mechanistic check.)
- **`NOT_SUPPORTED`** otherwise.
