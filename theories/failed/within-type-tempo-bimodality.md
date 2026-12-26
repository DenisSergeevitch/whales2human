# Within-Type Tempo Bimodality Across Three Oceans (`S02`, `S782M`, `S01`)

- **Verdict:** `UNIMODAL_RUBATO` (discrete fast/slow tempo sub-modes hypothesis **not supported** as a general within-type property; within-type tempo variation is consistent with unimodal continuous rubato once recording-date mixing is removed).
- **Pre-registration:** Frozen plan in commit `cacf679c8` ([`plan.md`](../../experiments/within-type-tempo-bimodality/plan.md)) before scoring; full tables in [`report.md`](../../experiments/within-type-tempo-bimodality/report.md) and [`results.json`](../../experiments/within-type-tempo-bimodality/results.json), independently verified by stdlib-only [`check.py`](../../experiments/within-type-tempo-bimodality/check.py).
- **Scope:** Exploratory reanalysis of familiar public catalogues ([S02](../../SOURCES.md#s02-pacific-codas), [S782M](../../SOURCES.md#s782m-mediterranean-dialects), [S01](../../SOURCES.md#s01-dominica-dialogues)). No discovery or progress bar changes.

## Summary of Results

Across **108** qualifying `(Catalogue, Cohort, CodaType)` cells (`S02`: `76`, `S782M`: `18`, `S01`: `14`; after dropping `412` contaminated and `17` exact-duplicate Balearic rows in `S782M`, `725` exact duplicates in `S02`, and `2` in `S01`):

1. **Primary (`WITHIN_DATE_DEMEANED`):** **`0 / 108` (`0.00%`)** cells meet the joint bimodality criteria (`Delta_BIC >= 10`, Ashman's `D >= 2.0`, `pi_min >= 0.10`, Silverman `p_unimodal < 0.05`). Median `Delta_BIC` falls from `+1.1290` (pooled raw) to `-0.8731` (demeaned), and median Sarle `BC` falls from `0.3723` to `0.3194` (well below `5/9 = 0.5556`). High-`Delta_BIC` demeaned cells (e.g., `S01 EC1 5R1` `+257.8314`, `D = 0.2701`; `S02 REG 51` `+182.3216`, `D = 0.1414`) are unimodal heavy-tailed scale mixtures, not separated fast/slow modes.
2. **Recording-date mixing explains pooled bimodality:** Between-date mean shifts account for a median **`34.13%`** (`R^2_date = 0.3413`) of total within-type `ln(Duration)` variance and produce all **`7 / 108` (`6.48%`)** pooled-raw bimodal cells (`S02`: `4`, `S01`: `3`, `S782M`: `0`), every one of which collapses to non-bimodal once demeaned by date.
3. **Within-single-date guard (`n >= 30`) & `S02` timing-grid sensitivity:** Overall **`17 / 179` (`9.50%`)** single-date cells are bimodal (`< 10%` pre-registered threshold): `0/18` in `S782M`, `5/106` (`4.72%`) in `S02` — dropping to **`1/63` (`1.59%`)** under `S02_POST1993` / `S02_FINE_GRID` because `4/5` Pacific single-date bimodal cells were pre-1994 — and `12/55` (`21.82%`) in `S01`.
4. **Targeted exception (`S01 EC1 1+1+3`):** All **`12/12`** bimodal single-date cells in `S01` belong to a single Dominica coda type (`EC1 1+1+3`, `n = 31..716`, `D = 2.22..8.80`, `p <= 0.0348`), whereas every other `S01` coda type is `0` bimodal. Because `DominicaCodas.csv` pools callers/units within a date, this single-type signal may reflect multi-whale or multi-bout mixing on the same day.

## Next

Test whether the `S01 EC1 1+1+3` single-date bimodality persists **within individual caller-resolved whales and continuous bouts** (e.g., on `S19A` / `S01` dialogue records with `Whale`/`IDN` and onset timestamps), or whether it disappears once callers and bouts are separated.
