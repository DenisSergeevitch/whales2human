# Plan: Net vertical displacement (depth_last - depth_first) vs. zpeak0 in pre-sonar S299R RC trains

## Question
Within deduplicated pre-sonar `ExposureType == 'BP'` regular click trains (`RC`) in `S299R`, does signed net vertical displacement (`depth_last - depth_first`) correlate with recorded `zpeak0` across deployment dates?

## Dataset & Hygiene Rules
- **Source:** `S299R` (`s299r_supplement.csv`, SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`). Reused Norwegian DTAG dataset (Stage 3; individual biosonar/kinematics; zero listener or social-call claim).
- **Deduplication:** Keep the first row per `(ind, sfromtot)` so repeated tag/start rows are counted once.
- **Pre-sonar cutoff:** Strictly restrict `P1` and `G1`–`G3` to rows with `ExposureType == 'BP'` (a row-level recording label) occurring strictly before each tag's first active sonar exposure (`CAS`, `HPS`, or `MPS`).
- **Sampling unit & inference:** Compute within-tag Spearman rank correlation `rho(depth_last - depth_first, zpeak0)` for tags with `>= 6` qualifying `RC` trains, average tag correlations within each deployment date (`ind[:-1]`), and run an exact two-sided sign-flip test across deployment dates (`N_BOOT = 5000` day bootstrap 95% CI).

## Specifications & Frozen Decision Rule
- **`P1` (Primary):** Deduplicated pre-sonar `BP` `RC` trains (`>= 6` trains/tag; reliable `RC` trains require `ClickN >= 5` and `ClickN / duration <= 5.0/s` when `label == 'RC'`).
- **`G1` (Deep subset):** `depth_first >= 200 m`.
- **`G2` (Pre-ship cutoff):** Strictly before each tag's first `NS` ship approach as well as active sonar.
- **`G3` (Foraging state):** `state == '3'`.
- **`G4` (All-BP row sensitivity):** All deduplicated `ExposureType == 'BP'` rows (including post-sonar `BP`).
- **Decision rule:** `SUPPORTED` if and only if `P1` and all four guards `G1`–`G4` have `>= 6` qualifying deployment dates, share the same sign as `P1`, and achieve exact two-sided `p_day < 0.01`. Otherwise `NOT_SUPPORTED`.
