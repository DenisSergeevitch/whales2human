# Plan: Edge vs. interior interval ratio in 6-click Pacific codas (S02)

## Question
In 6-click named-clan Pacific codas (`nclicks == 6`, `len(icis) == 5`) in `S02`, is the log edge-to-interior interval ratio `ln(((ICI1 + ICI5) / 2) / ((ICI2 + ICI3 + ICI4) / 3))` systematically nonzero across recording dates?

## Dataset & Hygiene Rules
- **Source:** `S02` (`pacific_coda_data.csv`, SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`). Reused Pacific coda catalogue (Stage 3; zero listener or next-move claim).
- **Hygiene:** Restrict to named Pacific clans (`REG`, `SH`, `FP`, `P1`, `P2`, `SL`, `SP`), read all recorded intervals `ICI1`–`ICI30`, enforce `nclicks == len(icis) + 1`, and exclude incomplete year-only dates (`len(date) < 8`, e.g., `1992`).
- **Sampling unit & inference:** Compute within-date score (`>= 6` codas/date in `P1`, `>= 20` in `G1`) and run a two-sided sign-flip permutation test (`N_PERM = 10000`, `N_BOOT = 5000`). In `G2`, compute each `(loc, date)` score separately (`>= 6` codas) before averaging across dates within each location.

## Specifications & Frozen Decision Rule
- **`P1`:** All named-clan Pacific codas on complete dates (`>= 6` codas/date).
- **`G1`:** Dense dates (`>= 20` codas/date).
- **`G2`:** Location-grouped (`(loc, date)` scores averaged within `loc`).
- **`G3`:** `REG` clan only.
- **`G4`:** `SH` clan only.
- **Decision rule:** `SUPPORTED` iff `P1` and `G1`–`G4` all have `>= 6` qualifying units, share the same sign as `P1`, and achieve `p < 0.01`. Otherwise `NOT_SUPPORTED`.
