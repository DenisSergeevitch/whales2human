# Plan: Vertical speed (vspeed_mean) vs. body acceleration (odba_rms) in focal pre-sonar S299R BUZZ bouts

## Question
In deduplicated focal (`Focal == 'TRUE'`) pre-sonar `BUZZ` rows in `S299R` (kinematics of the tagged whale during marked buzz intervals), does `vspeed_mean` correlate with `odba_rms` across deployment dates?

## Closest Prior Result & Distinguishing Observation
- Closest prior work: pre-sonar `S299R` behavioral/acoustic coupling analyses (see `SOURCES.md#s299r-regular-search-trains`). This test isolates focal-only (`Focal == 'TRUE'`) pre-sonar `BUZZ` rows grouped by deployment date (`ind[:-1]`) and tests depth (`G2`/`G3`), duration (`G4`), and all-rows sensitivity (`G1`).

## Dataset & Hygiene Rules
- **Source:** `S299R` (`s299r_supplement.csv`, SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`). Reused tagged-whale dataset (Stage 3; zero listener or next-move claim).
- **Hygiene:** Deduplicate rows on `(ind, sfromtot)` (keep first), cut strictly before each tag's first active sonar (`CAS`/`HPS`/`MPS`), restrict to `ExposureType == 'BP'` and `label == 'BUZZ'`, and filter `Focal == 'TRUE'` in `P1` and `G2`–`G4` (with `G1` testing all `Focal` rows as a sensitivity guard).
- **Attribution caveat:** `BUZZ` rows reflect tagged-whale kinematics during marked buzz intervals; click-level caller identity inside buzzes remains open (see `#2980`).
- **Sampling unit & inference:** Group by deployment date (`ind[:-1]`, `>= 6` rows/date), compute within-date Spearman `rho`, and run an exact two-sided sign-flip permutation test across dates (all `2^n` sign flips for `n <= 16`, `N_BOOT = 5000` bootstrap 95% CI).

## Specifications & Frozen Decision Rule
- **`P1`:** Focal (`Focal == 'TRUE'`) pre-sonar `BUZZ` rows (`>= 6` rows/date).
- **`G1`:** All `Focal` (`TRUE` + `FALSE`) pre-sonar `BUZZ` rows (`>= 6` rows/date).
- **`G2`:** Focal deep rows (`depth_first >= 300 m`, `>= 6` rows/date).
- **`G3`:** Focal shallower rows (`depth_first < 300 m`, `>= 6` rows/date).
- **`G4`:** Focal longer bouts (`duration >= 3.0 s`, `>= 6` rows/date).
- **Decision rule:** `SUPPORTED` iff `P1` and `G1`–`G4` all have `>= 6` qualifying dates, share the same sign as `P1`, and achieve exact two-sided `p < 0.01`. Otherwise `NOT_SUPPORTED`.
