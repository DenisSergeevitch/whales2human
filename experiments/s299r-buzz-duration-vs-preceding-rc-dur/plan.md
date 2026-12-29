# Plan · Foraging buzz duration vs. preceding reliable RC train duration in S299R

- **Stage:** Stage 3 (individual foraging kinematics/biosonar; zero listener or social-call claim; reused `S299R` recordings)
- **Dataset:** Pinned `S299R` (`s299r_supplement.csv`, SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`), deduplicated on `(ind, sfromtot)`, cut strictly before each whale's first active sonar exposure (`CAS`/`HPS`/`MPS`), with a priori reliability filter `ClickN >= 5` and `ClickN / duration <= 5.0/s` on `RC` trains (Isojunno et al. 2021 §2.3/§3.1).
- **Question:** Across paired `RC -> BUZZ` transitions (`<= 60 s`, reliable `RC`) before the first active sonar in `S299R`, does the duration of the preceding regular click train predict the duration of the ensuing foraging buzz (`Spearman rho(dur_prev_RC, dur_BUZZ)`)?
- **Primary statistic (`P1`):** within-whale Spearman `rho(dur_prev_RC, dur_BUZZ)` (`>= 10` pairs/whale), averaged equally across recording-day clusters.
- **Inference:** Exact two-sided sign-flip permutation test across recording-day clusters (`p_day`, seed `202612278`) with 5,000-draw day-cluster bootstrap 95% CI.
- **Pre-registered guards:**
- **`P1`:** All depths, before first sonar (`ExposureType == 'BP'`), `RC -> BUZZ` within `60 s`
- **`G1`:** Deep buzzes (`depth_first >= 200 m`)
- **`G2`:** Strictly before first `NS` ship approach
- **`G3`:** Partial OLS `ln(dur_BUZZ) ~ ln(dur_RC) + depth_first + odba_rms`
- **`G4`:** All `BP` rows (including post-exposure `BP`)
- **Decision rule:** `SUPPORTED` iff `P1` and all pre-registered guards (`G1`–`G4`) have exact `p_day < 0.01` with the same sign; otherwise `NOT_SUPPORTED`.
- **Verification:** `score.py --self-test` must pass, and an independent pure-Python stdlib `check.py` (zero `numpy`/`scipy`) must match all five specifications to `< 1e-9`.
