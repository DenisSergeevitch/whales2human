# Plan · Explicitly labeled foraging buzz depth vs. reliable regular-click depth (`S299R`)

- **Stage:** Stage 3 (individual foraging depth stratification; zero listener or social-call claim; reused recordings).
- **Closest prior results & shared recordings:** Directly tests the open limitation of `T-3619` (where unlabeled `5–20 s` gaps in `S429C` were `-53 m` shallower in Norway, suspected to reflect shallow non-buzz pauses rather than shallow buzzes) using **explicitly labeled** `BUZZ` vs. reliable `RC` trains in Norwegian `S299R` (`s299r_supplement.csv`, credit: Isojunno et al. 2021 / Sea Mammal Research Unit, St Andrews & FFI Norway). Distinguishing observation: once buzzes are explicitly separated from non-buzz pauses before the first active sonar, do Norwegian sperm whales buzz **deeper** (`mean(depth_first | BUZZ) - mean(depth_first | reliable RC) > 0`) or **shallower** (`< 0`) than their regular search clicking, including within deep (`>= 200 m`) foraging (`G1`)?

## Dataset & SHA-256 lock

- `s299r_supplement.csv`: `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`

## Primary estimand (`P1`)

- Deduplicate `(ind, sfromtot)` keeping the first row.
- Before-first-sonar filter: for each whale `ind`, keep rows with `sfromtot < min_sonar_sfromtot` (`ExposureType in {"CAS", "HPS", "MPS"}`) and `ExposureType == "BP"`.
- Keep:
  - `BUZZ` rows: `label == "BUZZ"` with finite `depth_first`;
  - reliable `RC` rows: `label == "RC"` with `ClickN >= 5`, `duration > 0`, `ClickN / duration <= 5.0` clicks/s, and finite `depth_first`.
- Within each whale having `>= 5` `BUZZ` rows and `>= 5` reliable `RC` rows, compute `d_z = mean(depth_first | BUZZ) - mean(depth_first | reliable RC)` (meters).
- Average equally across whales within each recording-day cluster (`ind[:-1]`), then equally across day-clusters (`mean_dz`).
- Inference: two-sided exact sign-flip test over day-clusters (`2^n` when `n <= 16`) and 95% day-cluster bootstrap CI (`5,000` draws, seed `20261226`).

## Pre-registered guards

- `G1`: Deep foraging only (`depth_first >= 200.0 m` for both `BUZZ` and `RC`).
- `G2`: Strictly before the first `NS` ship approach (`ExposureType in {"CAS", "HPS", "MPS", "NS"}` or `NS > 0`).
- `G3`: Median depth difference `median(depth_first | BUZZ) - median(depth_first | reliable RC)` (outlier-resistant).
- `G4`: All `BP` rows (including post-sonar `BP` rows, as a sensitivity check).

## Pre-registered decision rule

- **`SUPPORTED`** only if `P1` has exact `p_day < 0.01`, AND `G1`, `G2`, `G3`, and `G4` all preserve the same sign with exact `p_day < 0.01`.
- **`NOT_SUPPORTED`** otherwise.
