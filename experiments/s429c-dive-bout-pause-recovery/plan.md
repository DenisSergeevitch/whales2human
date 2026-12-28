# Plan · Mid-dive click-bout duration vs. subsequent pause duration (`S429C`)

- **Stage:** Stage 3 (individual foraging biosonar dynamics; zero listener or social-call claim; reused recordings).
- **Closest prior results & shared recordings:** Direct cross-dataset replication of `T-2982` (`s299r-rc-dur-vs-nonbuzz-pause`, which tested pre-grouped `RC` trains in Norway `S299R` and found `NOT_SUPPORTED` under `p < 0.01`) using raw individual usual-click timestamps across 7 global regions in `S429C` (`clall.txt` + `ListOfTagsUsed.txt`, credit: Tiago A. Marques' supplement and the original multi-site tag teams, including the Dominica Sperm Whale Project). Reuses the same `118` listed tags in `S429C` previously studied in `T-2677`, `T-2929`, `T-2972`, `T-2973`, `T-2974`, and `T-2978`. Distinguishing observation: whether longer uninterrupted click bouts predict longer subsequent mid-dive pauses (`beta > 0`, consistent with air-sac/motor recovery or patch exit) or shorter/null pauses (`beta <= 0`) once bout depth is controlled and recording-day clustering is enforced.

## Datasets & SHA-256 locks

1. `clall.txt`: `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2` (columns `sss` in seconds, `tag`, `z` in meters; already usual clicks).
2. `ListOfTagsUsed.txt`: `4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6` (`118` listed tags across 7 regions; excludes 32 unlisted sonar-exposed tags in `clall.txt`).

## Primary estimand (`P1`)

- Keep rows belonging to the `118` tags in `ListOfTagsUsed.txt` with finite `sss` and finite `z`.
- Sort each tag's clicks by `sss`.
- Split into contiguous bouts whenever consecutive `dt = sss_{i+1} - sss_i > 5.0 s`.
- Keep consecutive bout pairs `(k, k+1)` where both bouts have `>= 5` clicks, bout `k` has positive duration `bout_dur = t_end - t_start > 0`, and the intervening pause satisfies `5.0 < pause <= 60.0 s` (excluding surface/inter-dive intervals `> 60 s`).
- For each qualifying pair, define `x = ln(bout_dur)`, `y = ln(pause)`, and `z_km = mean(z_k) / 1000.0`.
- Within each tag having `>= 10` qualifying pairs and a well-conditioned design matrix (`det(X'X) > 1e-12`), fit OLS `y ~ 1 + x + z_km` and extract the partial slope `beta` on `ln(bout_dur)`.
- Average `beta` equally across qualifying tags (`mean_beta`), with a two-sided tag-level sign-flip permutation test (`10,000` draws, seed `20261226`) and 95% tag-level bootstrap CI (`5,000` draws, seed `20261226`).

## Pre-registered guards

- `G1`: Stricter pause cutoff `10.0 < pause <= 60.0 s` (split bouts at `dt > 10.0 s`).
- `G2`: Looser pause cutoff `3.0 < pause <= 60.0 s` (split bouts at `dt > 3.0 s`).
- `G3`: Recording-day clustering (`day_id = tag[:-1]` stripping the trailing deployment letter when `tag[-1].isalpha()`, averaging tag slopes equally within each recording day before permutation/bootstrap) to guard against multi-tag same-day dependence.
- `G4`: Deep foraging bouts only (`mean(z_k) >= 200 m`).

## Pre-registered decision rule

- **`SUPPORTED`** only if `P1` has `p_tag < 0.01`, AND `G1`, `G2`, `G3` (`p_day < 0.01`), and `G4` all preserve the same sign of `mean_beta` with `p < 0.01`.
- **`NOT_SUPPORTED`** otherwise.
