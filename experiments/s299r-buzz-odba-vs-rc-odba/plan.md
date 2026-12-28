# Plan · Body acceleration (`odba_rms`) during foraging buzzes vs. preceding regular click trains (`S299R`)

- **Stage:** Stage 3 (individual foraging kinematics and biosonar; zero listener or social-call claim; reused recordings).
- **Closest prior results & shared recordings:** Follows `T-2980` (`odba_rms` vs. off-axis `zpeak0` within `RC` trains) and `T-2472` (`search-to-buzz`) on `S299R` (`s299r_supplement.csv`, credit: Isojunno et al. 2021 / Sea Mammal Research Unit, St Andrews & FFI Norway). Distinguishing observation: whether terminal prey capture (`label == "BUZZ"`) is accompanied by a systematic surge in dynamic body acceleration (`ln(odba_buzz / odba_prev_rc) > 0`, active maneuvering/lunge) or a drop (`< 0`, stealth gliding) relative to the immediately preceding reliable search train before the first active sonar.

## Dataset & SHA-256 lock

- `s299r_supplement.csv`: `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`

## Primary estimand (`P1`)

- Deduplicate `(ind, sfromtot)` keeping the first occurrence, then sort each whale's rows chronologically by `sfromtot`.
- Before-first-sonar filter: for each whale `ind`, keep rows with `sfromtot < min_sonar_sfromtot` (`ExposureType in {"CAS", "HPS", "MPS"}`) and `ExposureType == "BP"`.
- Pair each consecutive `(row_i, row_{i+1})` within the same whale where:
  - `row_i["label"] == "RC"` and `row_i["nextLabel"] == "BUZZ"`, passing the a priori reliability filter (`ClickN >= 5`, `duration > 0`, `ClickN / duration <= 5.0` clicks/s);
  - `row_{i+1}["label"] == "BUZZ"` with `row_{i+1}["sfromtot"] - (row_i["sfromtot"] + row_i["duration"]) <= 60.0 s`;
  - both rows have finite positive `odba_rms`.
- Compute `d_odba = ln(odba_buzz / odba_prev_rc)`.
- Average equally across pairs within each whale (`>= 5` pairs), equally across whales within each recording-day cluster (`ind[:-1]`), and equally across day-clusters (`mean_d`).
- Inference: two-sided exact sign-flip test over day-clusters (`2^n` when `n <= 16`) and 95% day-cluster bootstrap CI (`5,000` draws, seed `20261226`).

## Pre-registered guards

- `G1`: Deep buzzes only (`depth_first >= 200.0 m` on the buzz row).
- `G2`: Strictly before the first `NS` ship approach (`ExposureType in {"CAS", "HPS", "MPS", "NS"}` or `NS > 0`).
- `G3` (secondary kinematic check): Paired fluke-stroke rate difference `(fluken_buzz / dur_buzz) - (fluken_rc / dur_rc)` (Hz, requiring finite `fluken >= 0` and `duration > 0` on both rows).
- `G4`: All `BP` rows (including post-sonar `BP` rows, as a sensitivity check).

## Pre-registered decision rule

- **`SUPPORTED`** only if `P1` has `p_day < 0.01`, AND `G1`, `G2`, and `G4` all preserve the same sign with `p_day < 0.01`. (`G3` is reported as a pre-registered secondary kinematic check.)
- **`NOT_SUPPORTED`** otherwise.
