# Plan · Fluke-stroke rate vs. regular search-click pace (`ICI_med`) in reliable `S299R` trains

- **Stage:** Stage 3 (individual foraging locomotion–biosonar coupling; zero listener or social-call claim; reused recordings).
- **Closest prior results & shared recordings:** Complements `T-2980` (`odba_rms` vs. off-axis `zpeak0`) and `T-3526` (`ln(ICI_med / ICI_first)`) on `S299R` (`s299r_supplement.csv`, credit: Isojunno et al. 2021 / Sea Mammal Research Unit, St Andrews & FFI Norway). Distinguishing observation: within a priori reliable regular search-click trains (`ClickN >= 5`, `rate <= 5/s`) before the first active sonar, does faster active swimming (`stroke_rate = fluken / duration`, Hz) predict shorter `ICI_med` (`Spearman rho(stroke_rate, ICI_med) < 0`, consistent with maintaining spatial biosonar sampling per meter traveled) or is click pace decoupled from fluke-stroke rate once depth and vertical speed are controlled (`G3`)?

## Dataset & SHA-256 lock

- `s299r_supplement.csv`: `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`

## Primary estimand (`P1`)

- Deduplicate `(ind, sfromtot)` keeping the first row.
- Before-first-sonar filter: for each whale `ind`, keep rows with `sfromtot < min_sonar_sfromtot` (`ExposureType in {"CAS", "HPS", "MPS"}`) and `ExposureType == "BP"`.
- A priori reliability filter (Isojunno et al. 2021 §2.3/§3.1): keep `label == "RC"` rows with `ClickN >= 5`, `duration > 0`, `ClickN / duration <= 5.0` clicks/s, finite positive `ICI_med`, and finite `fluken >= 0`.
- Define `stroke_rate = fluken / duration` (Hz).
- Within each whale (`>= 10` qualifying trains), compute Spearman rank correlation `rho(stroke_rate, ICI_med)`.
- Average equally across whales within each recording-day cluster (`ind[:-1]`), then equally across day-clusters (`mean_stat`).
- Inference: two-sided exact sign-flip test over day-clusters (`2^n` when `n <= 16`) and 95% day-cluster bootstrap CI (`5,000` draws, seed `20261226`).

## Pre-registered guards

- `G1`: Deep trains only (`depth_first >= 200.0 m`).
- `G2`: Strictly before the first `NS` ship approach (`ExposureType in {"CAS", "HPS", "MPS", "NS"}` or `NS > 0`).
- `G3`: Within-whale partial OLS `ln(ICI_med) ~ 1 + stroke_rate + depth_km + abs_vspeed` (`depth_first / 1000.0`, `|vspeed_mean|`, requiring finite covariates and `det(X'X) > 1e-12`).
- `G4`: `T-316` stricter click-count cut (`ClickN > 5`, i.e. `>= 6` clicks, and `ClickN / duration <= 5.0`).

## Pre-registered decision rule

- **`SUPPORTED`** only if `P1` has exact `p_day < 0.01`, AND `G1`, `G2`, `G3`, and `G4` all preserve the same sign with exact `p_day < 0.01`.
- **`NOT_SUPPORTED`** otherwise.
