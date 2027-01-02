# Plan · Post-buzz vs. pre-buzz reliable RC train duration in S299R

- **Stage:** Stage 3 (individual foraging kinematics/biosonar; zero listener or social-call claim; reused `S299R` recordings)
- **Dataset:** Pinned `S299R` (`s299r_supplement.csv`, SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`), deduplicated on `(ind, sfromtot)`, cut strictly before each whale's first active sonar exposure (`CAS`/`HPS`/`MPS`), with a priori reliability filter `ClickN >= 5` and `ClickN / duration <= 5.0/s` on `RC` trains (Isojunno et al. 2021 §2.3/§3.1).
- **Question:** Around a foraging buzz (`RC -> BUZZ -> RC`, each transition `<= 60 s`, reliable `RC` trains) before the first active sonar in `S299R`, is the reliable regular click train immediately *after* the buzz systematically shorter or longer (`ln(dur_after / dur_before)`) than the train immediately *before* it?
- **Primary statistic (`P1`):** within-whale mean `ln(dur_after / dur_before)` (`>= 5` triples/whale), averaged equally across recording-day clusters.
- **Inference:** Exact two-sided sign-flip permutation test across recording-day clusters (`p_day`, seed `202612276`) with 5,000-draw day-cluster bootstrap 95% CI.
- **Pre-registered guards:**
- **`P1`:** All depths, before first sonar (`ExposureType == 'BP'`), `RC -> BUZZ -> RC` within `60 s` each side
- **`G1`:** Deep buzzes (`depth_first >= 200 m`)
- **`G2`:** Strictly before first `NS` ship approach
- **`G3`:** Tighter transition window (`<= 30 s` each side)
- **`G4`:** All `BP` rows (including post-exposure `BP`)
- **Decision rule:** `SUPPORTED` iff `P1` and all pre-registered guards (`G1`–`G4`) have exact `p_day < 0.01` with the same sign; otherwise `NOT_SUPPORTED`.
- **Verification:** `score.py --self-test` must pass, and an independent pure-Python stdlib `check.py` (zero `numpy`/`scipy`) must match all five specifications to `< 1e-9`.
