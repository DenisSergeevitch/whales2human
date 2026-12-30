# Plan: Edge vs. interior interval ratio in 7-click Pacific codas (S02)

## Question
In 7-click named-clan Pacific codas (`nclicks == 7`, `len(icis) == 6`) in `S02`, is the log edge-to-interior interval ratio `ln(((ICI1 + ICI6) / 2) / ((ICI2 + ICI3 + ICI4 + ICI5) / 4))` systematically nonzero across recording dates and locations?

## Closest Prior Result & Distinguishing Observation
- Closest prior work: Pacific coda structure analyses on reused `S02` (see `SOURCES.md#s02-pacific-codas`). This test isolates a distinct scale-invariant interval-ratio / CV pattern across all 7 named Pacific clans (`REG`, `SH`, `FP`, `PALI`, `PO`, `RI`, `SI`), testing whether it holds across both location-level aggregation (`G2`) and major-clan splits (`G3` `REG`, `G4` `SH`).

## Dataset & Hygiene Rules
- **Source:** `S02` (`pacific_coda_data.csv`, SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`). Reused Pacific coda catalogue (Stage 3; zero listener or next-move claim).
- **Hygiene:** Restrict to all 7 actual named Pacific clans (`REG`, `SH`, `FP`, `PALI`, `PO`, `RI`, `SI`), read all recorded positive intervals `ICI1`–`ICI30`, enforce `nclicks == len(icis) + 1`, and exclude incomplete year-only dates (`len(date) < 8`, e.g., `1992`).
- **Sampling unit & inference:** Compute within-date score (`>= 6` codas/date in `P1`, `>= 20` in `G1`) and run a two-sided sign-flip permutation test (`N_PERM = 10000`, `N_BOOT = 5000`). In `G2`, compute each `(loc, date)` score separately (`>= 6` codas) before averaging across dates within each location.

## Specifications & Frozen Decision Rule
- **`P1`:** All 7 named-clan Pacific codas on complete dates (`>= 6` codas/date).
- **`G1`:** Dense dates (`>= 20` codas/date).
- **`G2`:** Location-grouped (`(loc, date)` scores averaged within `loc`).
- **`G3`:** `REG` clan only (`>= 6` codas/date).
- **`G4`:** `SH` clan only (`>= 6` codas/date).
- **Decision rule:** `SUPPORTED` iff `P1` and `G1`–`G4` all have `>= 6` qualifying units, share the same sign as `P1`, and achieve `p < 0.01`. Otherwise `NOT_SUPPORTED`.
