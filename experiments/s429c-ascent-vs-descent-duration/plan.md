# Plan · Post-peak vs. pre-peak acoustic dive duration (`S429C`)

- **Stage:** Stage 3 (individual foraging dive timing; zero listener or social-call claim; reused recordings).
- **Closest prior results & shared recordings:** Direct temporal companion to `T-2978` (ascent vs. descent click-onset/offset depth on `S429C`) and `T-2972` (ascent vs. descent click jitter on `S429C`). Reuses the same `118` listed tags in `S429C` (`clall.txt` + `ListOfTagsUsed.txt`, credit: Tiago A. Marques' supplement and the original multi-site tag teams, including the Dominica Sperm Whale Project). Distinguishing observation: whether the acoustic post-peak interval (`t_last_usual - t_peak`) is systematically shorter (`d_t < 0`, consistent with late peak depth and/or early ascent silence) or longer (`d_t > 0`, consistent with early peak depth followed by prolonged bottom/ascent foraging) than the acoustic pre-peak interval (`t_peak - t_first_usual`) across global regions and under recording-day clustering.

## Datasets & SHA-256 locks

1. `clall.txt`: `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`
2. `ListOfTagsUsed.txt`: `4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6` (`118` listed tags across 7 regions; excludes 32 unlisted sonar-exposed tags in `P1`, `G1`–`G3`).

## Primary estimand (`P1`)

- Keep clicks belonging to the `118` listed tags with finite `sss` and `z`, sorted by `sss`.
- Split each tag's clicks into dives whenever consecutive `dt > 120.0 s`.
- Keep deep dives satisfying: `max_dive_z >= 200.0 m`, acoustic duration `t_last - t_first >= 300.0 s`, `>= 30` clicks, and strictly interior peak index `0 < i_peak < len(dive) - 1` (first index achieving `max_dive_z`), so both `t_pre = t_peak - t_first > 0` and `t_post = t_last - t_peak > 0`.
- For each dive, compute `d_t = ln(t_post / t_pre)`.
- Average `d_t` equally across dives within each tag (requiring `>= 3` qualifying dives per tag), then equally across tags (`mean_dt`).
- Inference: two-sided tag-level sign-flip permutation test (`10,000` draws, seed `20261226`) and 95% bootstrap CI (`5,000` draws, seed `20261226`).

## Pre-registered guards

- `G1`: Very deep dives only (`max_dive_z >= 400.0 m`).
- `G2`: Recording-day clustering (`day_id = tag[:-1]` stripping trailing alphabetic deployment letter, averaging tag means equally within each day before permutation/bootstrap).
- `G3`: Drop each tag's last dive (guards against tag detachment truncating the final dive's ascent).
- `G4`: All tags in `clall.txt` (including the 32 unlisted sonar-exposed tags, as a sensitivity check only).

## Pre-registered decision rule

- **`SUPPORTED`** only if `P1` has `p_tag < 0.01`, AND `G1`, `G2` (`p_day < 0.01`), `G3`, and `G4` all preserve the same sign of `mean_dt` with `p < 0.01`.
- **`NOT_SUPPORTED`** otherwise.
