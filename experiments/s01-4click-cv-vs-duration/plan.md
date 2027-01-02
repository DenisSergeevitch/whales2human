# Plan: Interval CV vs. total duration in one-copy 4-click Dominica codas (S01)

## Question
In one-copy 4-click Dominica codas (`nClicks == 4`, `len(icis) == 3`, later-listed `tools/coda-pairs.csv` views dropped) in `S01`, does scale-invariant within-coda interval CV (`sd(ICIs) / mean(ICIs)`) correlate with total duration across normalized dates and units?

## Closest Prior Result & Distinguishing Observation
- Closest prior work: Dominica coda interval analyses on reused `S01` (see `SOURCES.md#s01-dominica-dialogues`). This test applies one-copy dual-tag deduplication (`tools/coda-pairs.csv`, `table == 'DominicaCodas'`), normalizes `/` and `-` dates, and tests replication across dense dates (`G1`), `(unit, date)` grouping (`G2`), and early (`<= 2014`, `G3`) vs. later (`>= 2015`, `G4`) field years.

## Dataset & Hygiene Rules
- **Source:** `S01` (`DominicaCodas.csv`, SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`). Reused Dominica coda catalogue (Stage 3; zero listener or next-move claim).
- **Hygiene:** Normalize `/` and `-` date separators to `DD/MM/YYYY`, stop reading `ICI1`–`ICI9` at the first missing/nonpositive interval, enforce `nClicks == len(icis) + 1`, and drop later-listed dual-tag views (`other_line` where `table == 'DominicaCodas'` in `tools/coda-pairs.csv`, 1-based CSV file line) directly in `P1`.
- **Sampling unit & inference:** Compute within-date score (`>= 6` codas/date in `P1`, `>= 20` in `G1`; for two-type contrasts, `>= 6` codas of each type) and run a two-sided sign-flip permutation test (`N_PERM = 10000`, `N_BOOT = 5000`). In `G2`, compute each `(unit, date)` score separately before averaging within `unit`.

## Specifications & Frozen Decision Rule
- **`P1`:** All one-copy Dominica codas on normalized dates.
- **`G1`:** Dense dates (`>= 20` qualifying codas/date; `>= 10` per type for two-type contrast).
- **`G2`:** Unit-grouped (`(unit, date)` scores averaged within `unit`).
- **`G3`:** Early years (`year <= 2014`).
- **`G4`:** Later years (`year >= 2015`).
- **Decision rule:** `SUPPORTED` iff `P1` and `G1`–`G4` all have `>= 6` qualifying units, share the same sign as `P1`, and achieve `p < 0.01`. Otherwise `NOT_SUPPORTED`.
