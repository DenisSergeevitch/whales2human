# Plan · Opening vs. median inter-click interval inside reliable `S299R` regular click trains

- **Stage:** Stage 3 (individual foraging biosonar dynamics; zero listener or social-call claim; reused recordings).
- **Closest prior results & shared recordings:** Follows `T-2472` (which used intra-train `ln(ICI_med / ICI_first)` to forecast imminent foraging buzzes in `S299R`) and `T-2929` (within-bout ICI drift in `S429C`). Reuses `S299R` (`s299r_supplement.csv`, credit: Isojunno et al. 2021 / Sea Mammal Research Unit, St Andrews & FFI Norway). Distinguishing observation: whether reliable regular click trains before the first active sonar systematically accelerate (`ln(ICI_med / ICI_first) < 0`) or decelerate (`> 0`) on average across day-clusters, and whether that intra-train shift is driven specifically by buzz-ending trains (`G1` contrast) or holds across all deep reliable `RC` trains.

## Dataset & SHA-256 lock

- `s299r_supplement.csv`: `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`

## Primary estimand (`P1`)

- Deduplicate `(ind, sfromtot)` keeping the first row.
- Before-first-sonar filter: for each whale `ind`, compute `t_sonar = min(sfromtot)` over rows with `ExposureType in {"CAS", "HPS", "MPS"}` (`+inf` if none), and keep rows with `sfromtot < t_sonar` and `ExposureType == "BP"`.
- A priori reliability filter (Isojunno et al. 2021 §2.3/§3.1): keep `label == "RC"` rows with `ClickN >= 5`, `duration > 0`, `ClickN / duration <= 5.0` clicks/s, and finite positive `ICI_first` and `ICI_med`.
- Compute `d = ln(ICI_med / ICI_first)` for each train.
- Aggregate equally across trains within each whale (`>= 5` qualifying trains), equally across whales within each recording-day cluster (`day_id = ind[:-1]` when trailing character is alphabetic, grouping `sw16_134a`/`sw16_134b`), and equally across day-clusters (`mean_d`).
- Inference: two-sided exact sign-flip permutation test over day-clusters (`2^n` when `n <= 16`, else `10,000` draws) and 95% day-cluster bootstrap CI (`5,000` draws, seed `20261226`).

## Pre-registered guards

- `G1` (mechanistic contrast): Within-cluster difference `mean(d | nextLabel == "BUZZ") - mean(d | nextLabel == "RC")` (requiring `>= 3` trains of each class per whale).
- `G2`: Deep trains only (`depth_first >= 200.0 m`).
- `G3`: Strictly before the first `NS` ship approach (`sfromtot < min(sfromtot)` over rows with `ExposureType in {"CAS", "HPS", "MPS", "NS"}` or `NS > 0`).
- `G4`: `T-316` stricter click-count cut (`ClickN > 5`, i.e. `>= 6` clicks, and `ClickN / duration <= 5.0`).

## Pre-registered decision rule

- **`SUPPORTED`** only if `P1` has `p_day < 0.01`, AND `G2`, `G3`, and `G4` all preserve the same sign of `mean_d` with `p_day < 0.01`. (`G1` is reported as a pre-registered mechanistic contrast.)
- **`NOT_SUPPORTED`** otherwise.
