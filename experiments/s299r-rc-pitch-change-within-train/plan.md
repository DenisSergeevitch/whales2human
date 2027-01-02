# Plan · Within-train pitch shift during reliable regular search-click trains in S299R

- **Stage:** Stage 3 (individual foraging kinematics/biosonar; zero listener or social-call claim; reused `S299R` recordings)
- **Dataset:** Pinned `S299R` (`s299r_supplement.csv`, SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`), deduplicated on `(ind, sfromtot)`, cut strictly before each whale's first active sonar exposure (`CAS`/`HPS`/`MPS`), with a priori reliability filter `ClickN >= 5` and `ClickN / duration <= 5.0/s` on `RC` trains (Isojunno et al. 2021 §2.3/§3.1).
- **Question:** Within reliable regular search-click trains (`label == 'RC'`, `ClickN >= 5`, `rate <= 5/s`) before the first active sonar in `S299R`, does mean body pitch shift upward or downward relative to train-start pitch (`pitch_mean - pitch_first`, rad)?
- **Primary statistic (`P1`):** within-whale mean `pitch_mean - pitch_first` (rad, positive = nose-up relative to train start), averaged equally across recording-day clusters (`>= 10` trains/whale).
- **Inference:** Exact two-sided sign-flip permutation test across recording-day clusters (`p_day`, seed `202612272`) with 5,000-draw day-cluster bootstrap 95% CI.
- **Pre-registered guards:**
- **`P1`:** All depths, before first sonar (`ExposureType == 'BP'`), reliable `RC` trains
- **`G1`:** Deep trains (`depth_first >= 200 m`)
- **`G2`:** Strictly before first `NS` ship approach
- **`G3`:** Subset with `nextLabel == 'RC'` only (excluding `BUZZ`-followed trains)
- **`G4`:** All `BP` rows (including post-exposure `BP`)
- **Decision rule:** `SUPPORTED` iff `P1` and all pre-registered guards (`G1`–`G4`) have exact `p_day < 0.01` with the same sign; otherwise `NOT_SUPPORTED`.
- **Verification:** `score.py --self-test` must pass, and an independent pure-Python stdlib `check.py` (zero `numpy`/`scipy`) must match all five specifications to `< 1e-9`.
