# Plan: Normalized edge asymmetry (ICI_last - ICI1) / sum(ICIs) vs. duration in Mediterranean codas (S782M)

## Question
Across clean Mediterranean codas (`>= 4` clicks, `nclicks == len(icis) + 1`) in `S782M`, does normalized edge asymmetry `(ICI_last - ICI1) / sum(ICIs)` correlate with total coda duration?

## Dataset & Hygiene Rules
- **Source:** `S782M` (`med.csv`, SHA-256 `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`). Reused Mediterranean coda catalogue (Stage 3; zero listener or next-move claim).
- **Hygiene:** Filter `codacontam == 'clean'`, exclude known duplicate `codanum` rows (`MED_DUPS`), and enforce `nclicks == len(icis) + 1` (excluding `codanum 5649`, which lists `nclicks = 5` with 3 positive intervals).
- **Sampling unit & inference:** Within-date score (`>= 6` codas/date in `P1`, `>= 15` in `G1`) with two-sided sign-flip permutation test (`N_PERM = 10000`, `N_BOOT = 5000`).

## Specifications & Frozen Decision Rule
- **`P1`:** All clean Mediterranean codas (`>= 6` codas/date).
- **`G1`:** Dense dates (`>= 15` codas/date).
- **`G2`:** Year-grouped (date scores averaged within `year`).
- **`G3`:** Balearic basin (`BAL`) only.
- **`G4`:** Hellenic Trench (`HEL`) only.
- **Decision rule:** `SUPPORTED` iff `P1` and `G1`–`G4` all have `>= 6` qualifying units, share the same sign as `P1`, and achieve `p < 0.01`. Otherwise `NOT_SUPPORTED`.
