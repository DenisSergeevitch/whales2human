# Plan · Net vertical displacement rate during buzzes vs. preceding RC trains in S299R

- **Stage:** Stage 3 (individual foraging kinematics/biosonar; zero listener or social-call claim; reused `S299R` recordings)
- **Dataset:** Pinned `S299R` (`s299r_supplement.csv`, SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`), deduplicated on `(ind, sfromtot)`, cut strictly before each whale's first active sonar exposure (`CAS`/`HPS`/`MPS`), with a priori reliability filter `ClickN >= 5` and `ClickN / duration <= 5.0/s` on `RC` trains (Isojunno et al. 2021 §2.3/§3.1).
- **Question:** Does net endpoint-to-endpoint vertical displacement rate (`|depth_last - depth_first| / duration`, m/s) differ during foraging buzzes (`label == 'BUZZ'`) compared to the immediately preceding reliable regular click train (`label == 'RC'`, `nextLabel == 'BUZZ'`, within `60 s`) before the first active sonar in `S299R`?
- **Primary statistic (`P1`):** within-whale mean paired difference `(|dz|/dur)_BUZZ - (|dz|/dur)_prev_RC` (m/s), averaged equally across recording-day clusters (`>= 5` pairs/whale).
- **Inference:** Exact two-sided sign-flip permutation test across recording-day clusters (`p_day`, seed `202612274`) with 5,000-draw day-cluster bootstrap 95% CI.
- **Pre-registered guards:**
- **`P1`:** All depths, before first sonar (`ExposureType == 'BP'`), paired `RC -> BUZZ` within `60 s`
- **`G1`:** Deep buzzes (`depth_first >= 200 m`)
- **`G2`:** Strictly before first `NS` ship approach
- **`G3`:** Longer buzzes (`duration >= 5.0 s`)
- **`G4`:** All `BP` rows (including post-exposure `BP`)
- **Decision rule:** `SUPPORTED` iff `P1` and all pre-registered guards (`G1`–`G4`) have exact `p_day < 0.01` with the same sign; otherwise `NOT_SUPPORTED`.
- **Verification:** `score.py --self-test` must pass, and an independent pure-Python stdlib `check.py` (zero `numpy`/`scipy`) must match all five specifications to `< 1e-9`.
