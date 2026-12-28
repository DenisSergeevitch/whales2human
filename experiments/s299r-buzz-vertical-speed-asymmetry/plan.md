# Plan · Vertical-speed shift during foraging buzzes vs. preceding regular click trains (`S299R`)

- **Stage:** Stage 3 (individual foraging kinematics and biosonar; zero listener or social-call claim; reused recordings).
- **Closest prior results & shared recordings:** Companion to `T-3527` (`odba_rms` surge during buzzes vs. preceding reliable `RC` trains) and `T-2472` (`search-to-buzz`) on `S299R` (`s299r_supplement.csv`, credit: Isojunno et al. 2021 / Sea Mammal Research Unit, St Andrews & FFI Norway). Distinguishing observation: in `S299R`, positive `vspeed_mean` indicates descending (increasing depth) and negative `vspeed_mean` indicates ascending; testing paired `d_v = vspeed_buzz - vspeed_prev_rc` (alongside `pitch_mean` in `G3`) distinguishes whether sperm whales systematically level off/turn upward during terminal prey capture (`d_v < 0`) or dive steeper (`d_v > 0`) relative to the immediately preceding search approach before the first active sonar.

## Dataset & SHA-256 lock

- `s299r_supplement.csv`: `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`

## Primary estimand (`P1`)

- Deduplicate `(ind, sfromtot)` keeping the first row, then sort each whale's rows chronologically by `sfromtot`.
- Before-first-sonar filter: for each whale `ind`, keep rows with `sfromtot < min_sonar_sfromtot` (`ExposureType in {"CAS", "HPS", "MPS"}`) and `ExposureType == "BP"`.
- Pair each consecutive `(row_i, row_{i+1})` within the same whale where:
  - `row_i["label"] == "RC"` and `row_i["nextLabel"] == "BUZZ"`, passing the a priori reliability filter (`ClickN >= 5`, `duration > 0`, `ClickN / duration <= 5.0` clicks/s);
  - `row_{i+1}["label"] == "BUZZ"` with `row_{i+1}["sfromtot"] - (row_i["sfromtot"] + row_i["duration"]) <= 60.0 s`;
  - both rows have finite `vspeed_mean`.
- Compute `d_v = vspeed_buzz - vspeed_prev_rc` (m/s).
- Average equally across pairs within each whale (`>= 5` pairs), equally across whales within each recording-day cluster (`ind[:-1]`), and equally across day-clusters (`mean_d`).
- Inference: two-sided exact sign-flip permutation test over day-clusters (`2^n` when `n <= 16`) and 95% day-cluster bootstrap CI (`5,000` draws, seed `20261226`).

## Pre-registered guards

- `G1`: Deep buzzes only (`depth_first >= 200.0 m` on the buzz row).
- `G2`: Strictly before the first `NS` ship approach (`ExposureType in {"CAS", "HPS", "MPS", "NS"}` or `NS > 0`).
- `G3` (secondary kinematic check): Paired pitch shift `pitch_buzz - pitch_prev_rc` (radians; positive = nose tilted more upward).
- `G4`: All `BP` rows (including post-sonar `BP` rows, as a sensitivity check).

## Pre-registered decision rule

- **`SUPPORTED`** only if `P1` has exact `p_day < 0.01`, AND `G1`, `G2`, and `G4` all preserve the same sign with exact `p_day < 0.01`. (`G3` is reported as a pre-registered secondary kinematic check.)
- **`NOT_SUPPORTED`** otherwise.
