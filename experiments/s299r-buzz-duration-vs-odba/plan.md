# Plan · Foraging buzz duration vs. body acceleration (`odba_rms`) in `S299R`

- **Stage:** Stage 3 (individual foraging kinematics; zero listener or social-call claim; reused recordings).
- **Closest prior results & shared recordings:** Follows `T-3527` (which showed `odba_rms` surges `+70%` during buzzes relative to preceding `RC` trains) and `T-3529` (leveling/pitch-up during buzzes) on `S299R` (`s299r_supplement.csv`, credit: Isojunno et al. 2021 / Sea Mammal Research Unit, St Andrews & FFI Norway). Distinguishing observation: *within* foraging buzzes before the first active sonar, do longer buzzes involve higher mean dynamic body acceleration (`Spearman rho(duration, odba_rms) > 0`, prolonged active chases) or lower acceleration (`< 0`, brief high-energy lunges vs. longer lower-effort stalking)?

## Dataset & SHA-256 lock

- `s299r_supplement.csv`: `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`

## Primary estimand (`P1`)

- Deduplicate `(ind, sfromtot)` keeping the first row.
- Before-first-sonar filter: for each whale `ind`, keep rows with `sfromtot < min_sonar_sfromtot` (`ExposureType in {"CAS", "HPS", "MPS"}`) and `ExposureType == "BP"`.
- Keep `label == "BUZZ"` rows with finite positive `duration` and finite positive `odba_rms`.
- Within each whale (`>= 10` qualifying buzzes), compute Spearman rank correlation `rho(duration, odba_rms)`.
- Average equally across whales within each recording-day cluster (`ind[:-1]`), then equally across day-clusters (`mean_stat`).
- Inference: two-sided exact sign-flip test over day-clusters (`2^n` when `n <= 16`) and 95% day-cluster bootstrap CI (`5,000` draws, seed `20261226`).

## Pre-registered guards

- `G1`: Deep buzzes only (`depth_first >= 200.0 m`).
- `G2`: Strictly before the first `NS` ship approach (`ExposureType in {"CAS", "HPS", "MPS", "NS"}` or `NS > 0`).
- `G3`: Within-whale partial OLS `ln(odba_rms) ~ 1 + ln(duration) + depth_km` (`depth_first / 1000.0`, requiring finite `depth_first` and `det(X'X) > 1e-12`).
- `G4`: All `BP` rows (including post-sonar `BP` rows, as a sensitivity check).

## Pre-registered decision rule

- **`SUPPORTED`** only if `P1` has exact `p_day < 0.01`, AND `G1`, `G2`, `G3`, and `G4` all preserve the same sign with exact `p_day < 0.01`.
- **`NOT_SUPPORTED`** otherwise.
