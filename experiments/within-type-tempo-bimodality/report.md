# T-3594 · Two tempos inside one coda type: not detected by this test

Tables for [the result page](../../theories/failed/within-type-tempo-bimodality.md). @lebedevilya with Antigravity, corrected with an AI agent · [#3594](https://github.com/DenisSergeevitch/whales2human/pull/3594).

- **Planned verdict:** `UNIMODAL_RUBATO`, the plan's name for under 10% on both counts. It does not show that calls have one tempo ([section 7](#7-added-after-scoring)).
- **With each coda counted once it is `HETEROGENEOUS_OR_DATE_ARTIFACT`** ([corrected on 27 December 2026](../../theories/failed/within-type-tempo-bimodality.md#counted-again-each-coda-once)). Neither verdict is firm: 12 of 20 other seeds give the new one, 4,000 resamples the old one. All tables below are those of the first count, in which a coda on two tags counts twice.
- **Frozen plan commit:** `cacf679c8` ([`plan.md`](plan.md))
- **Framing:** Exploratory reanalysis of three familiar public coda catalogues ([S02](../../SOURCES.md#s02-pacific-codas), [S782M](../../SOURCES.md#s782m-mediterranean-dialects), [S01](../../SOURCES.md#s01-dominica-dialogues)). Does not change any discovery or the progress bar.
- **Inputs (SHA-256 verified, never redistributed):**
  - `S02`: `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`
  - `S782M`: `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`
  - `S01`: `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`

## 1. Corpus Hygiene & Deduplication Summary

| Catalogue | Raw rows | Contaminated dropped | Exact duplicates dropped | Kept rows |
| --- | ---: | ---: | ---: | ---: |
| `S02` (Pacific, 7 clans) | 24237 | — | 725 | 22021 |
| `S782M` (Mediterranean, `BAL`/`HEL`) | 5291 | 412 | 17 (`BAL` 17, `HEL` 0) | 4861 |
| `S01` (Caribbean, `EC1`/`EC2`) | 8719 | — | 2 | 8104 |

The plan names 19 exact duplicates in `S782M`. Two of them are marked contaminated in both copies, so the clean filter removed them first and 17 were left to drop.

## 2. Overall & Per-Ocean Summary

Across **108** groups (one coda type in one clan or region), called cells below (`n >= 50` calls across `>= 5` dates with `>= 3` calls/date):
- **Primary (`WITHIN_DATE_DEMEANED`):** **0 / 108** (`0.00%`) pass all criteria, in **0 / 3** oceans. Median `Delta_BIC = -0.8731`, median Sarle `BC = 0.3194`.
- **Secondary (`POOLED_RAW`, matched calls/dates):** **7 / 108** (`6.48%`) appear bimodal when dates are pooled. Median `Delta_BIC = +1.1290`, median Sarle `BC = 0.3723`, median between-date variance share `R^2_date = 0.3413` (`34.13%`).
- **Within-single-date guard (`SINGLE_DATE`, `n >= 30`):** **17 / 179** (`9.50%`) pass all criteria.

| Scope | Primary cells | Bimodal (Within-Date Demeaned) | Bimodal (Pooled Raw) | Single-Date cells (`n >= 30`) | Bimodal (Single-Date) |
| --- | ---: | ---: | ---: | ---: | ---: |
| `S02` (Pacific) | 76 | 0 (0.00%) | 4 (5.26%) | 106 | 5 (4.72%) |
| `S782M` (Mediterranean) | 18 | 0 (0.00%) | 0 (0.00%) | 18 | 0 (0.00%) |
| `S01` (Caribbean) | 14 | 0 (0.00%) | 3 (21.43%) | 55 | 12 (21.82%) |
| **All 3 oceans** | **108** | **0 (0.00%)** | **7 (6.48%)** | **179** | **17 (9.50%)** |

## 3. `S02` Timing-Grid Quantization Sensitivity

Restricting `S02` from all `22021` kept rows to `year >= 1994` (`S02_POST1993`: `13866` rows) and further excluding `3` coarse `>= 50%` 10-ms-grid `(date, clan)` pairs (`S02_FINE_GRID`: `13866` rows):

| `S02` Guard | Primary cells | Bimodal (Demeaned) | Bimodal (Pooled Raw) | Single-Date cells | Bimodal (Single-Date) |
| --- | ---: | ---: | ---: | ---: | ---: |
| `S02` (all years) | 76 | 0 (0.00%) | 4 (5.26%) | 106 | 5 (4.72%) |
| `S02_POST1993` (`year >= 1994`) | 43 | 0 (0.00%) | 2 (4.65%) | 63 | 1 (1.59%) |
| `S02_FINE_GRID` (`year >= 1994` & fine grid) | 43 | 0 (0.00%) | 2 (4.65%) | 63 | 1 (1.59%) |

In `S02`, **4 of 5** bimodal single-date cells were recorded in `year <= 1993`, leaving **1 / 63** (`1.59%`) from 1994 on. `S02_FINE_GRID` is not a second check: its 3 pairs are from 1993, so it removes nothing beyond the year filter.

*Added after scoring.* The year filter also drops well-timed years. The coarse rows run from June 1992 to April 1993, in steps of 12.5 ms rounded to 5 ms (reported by @sergey-nechaev in draft [#3399](https://github.com/DenisSergeevitch/whales2human/pull/3399), see [the 4-click audit](../../theories/current/weber-4click-audit.md#timing-grid-sensitivity-added-after-scoring)). The planned 10 ms rule misses most of them. Without only these rows **4 / 91** `S02` single-date cells pass. The one that goes is `FP` `49` on 1992-10-22.

## 4. Pooled-Raw Bimodal Cells That Collapse After Within-Date Demeaning

| Catalogue | Cohort | CodaType | `n` | Dates | `R^2_date` | Raw `Delta_BIC` | Raw `D` | Raw `p` | Demeaned `Delta_BIC` | Demeaned `D` | Demeaned `p` | Single dates that pass |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `S02` | `FP` | `49` | 100 | 6 | 0.6378 | +45.8225 | 5.0265 | 0.0100 | -0.2933 | 0.2724 | 0.0448 | 1 of 1 |
| `S02` | `PO` | `89` | 184 | 10 | 0.5760 | +56.5837 | 2.3665 | 0.0050 | +29.1850 | 1.0036 | 0.2040 | 0 of 1 |
| `S02` | `REG` | `81` | 589 | 39 | 0.2774 | +42.3014 | 3.0792 | 0.0448 | -10.2265 | 2.0721 | 0.3085 | 2 of 7 |
| `S02` | `RI` | `47` | 76 | 9 | 0.5147 | +20.8954 | 3.7547 | 0.0050 | -12.4000 | 0.2199 | 0.4279 | 0 of 0 |
| `S01` | `EC1` | `1+1+3` | 3565 | 62 | 0.3249 | +828.1172 | 3.5812 | 0.0050 | +140.5554 | 0.5701 | 0.3333 | 12 of 25 |
| `S01` | `EC1` | `9i` | 97 | 17 | 0.5069 | +18.6909 | 4.5035 | 0.0199 | -1.2291 | 1.0042 | 0.6915 | 0 of 0 |
| `S01` | `EC2` | `5R3` | 623 | 6 | 0.1184 | +72.5867 | 3.0844 | 0.0398 | +20.8506 | 1.0008 | 0.1741 | 0 of 6 |

3 of the 7 also pass inside single dates, so mixing of dates cannot be their whole cause. For `FP` `49` that date is one with coarse timing.

## 5. Top 10 Within-Date Demeaned Cells by `Delta_BIC`

Of the 108 cells, 33 reach `Delta_BIC >= 10`, 25 reach `D >= 2`, 89 reach `pi_min >= 0.10` and 18 reject one mode at `p < 0.05`. None does all four. Where `Delta_BIC` is high and `D` is close to 0, the two fitted parts share a centre and differ mainly in width. That is not true of the 6 cells with `Delta_BIC >= 10` and `D >= 2`: `S02 PALI 73` (`D = 2.29`, `pi_min = 0.034`, fails on `pi_min`); `S02 RI 64` (`D = 3.36`, `pi_min = 0.042`, fails on `pi_min`, `p`); `S02 SH 33` (`D = 4.13`, `pi_min = 0.007`, fails on `pi_min`); `S02 SH 43` (`D = 10.17`, `pi_min = 0.010`, fails on `pi_min`); `S02 SH 513` (`D = 4.82`, `pi_min = 0.080`, fails on `pi_min`, `p`); `S01 EC1 7D1` (`D = 2.45`, `pi_min = 0.135`, fails on `p`).

| Catalogue | Cohort | CodaType | `n` | Dates | `Delta_BIC` | Ashman `D` | `pi_min` | Sarle `BC` | Silverman `p` | Fails on |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `S01` | `EC1` | `5R1` | 1507 | 67 | +257.8314 | 0.2701 | 0.2296 | 0.1329 | 0.7662 | `D`, `p` |
| `S02` | `REG` | `51` | 1168 | 49 | +182.3216 | 0.1414 | 0.3128 | 0.2093 | 0.9552 | `D`, `p` |
| `S02` | `SH` | `313` | 353 | 29 | +162.4866 | 0.6152 | 0.1344 | 0.4322 | 0.1045 | `D`, `p` |
| `S02` | `REG` | `71` | 492 | 39 | +150.6421 | 0.0041 | 0.2577 | 0.1673 | 0.0050 | `D` |
| `S01` | `EC1` | `1+1+3` | 3565 | 62 | +140.5554 | 0.5701 | 0.2220 | 0.3711 | 0.3333 | `D`, `p` |
| `S02` | `FP` | `35` | 152 | 7 | +119.3164 | 0.0601 | 0.0889 | 0.2323 | 0.0050 | `D`, `pi_min` |
| `S02` | `RI` | `45` | 310 | 17 | +93.6767 | 0.6582 | 0.2289 | 0.4150 | 0.8308 | `D`, `p` |
| `S02` | `REG` | `59` | 705 | 16 | +66.2330 | 1.1569 | 0.3432 | 0.3969 | 0.1741 | `D`, `p` |
| `S02` | `SH` | `33` | 459 | 20 | +50.2611 | 4.1318 | 0.0071 | 0.2542 | 0.0249 | `pi_min` |
| `S02` | `SI` | `33` | 99 | 8 | +47.2893 | 1.0330 | 0.1044 | 0.5366 | 0.3035 | `D`, `p` |

## 6. Single-Date Bimodal Cells (`n >= 30`)

Across all `179` single-date cells, `17` (`9.50%`) pass the joint bimodality criteria: `0/18` in `S782M`, `5/106` in `S02` (`1/63` from 1994 on), and `12/55` in `S01` — where **all `12/12` bimodal `S01` single-date cells** belong to a single coda type (`EC1 1+1+3`).

| Catalogue | Cohort | CodaType | Date | `n` | `Delta_BIC` | Ashman `D` | `pi_min` | Sarle `BC` | Silverman `p` |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `S02` | `FP` | `49` | 1992-10-22 | 35 | +26.9629 | 6.5169 | 0.4847 | 0.6781 | 0.0050 |
| `S02` | `REG` | `62` | 1991-04-05 | 34 | +19.3852 | 5.8189 | 0.4706 | 0.5916 | 0.0050 |
| `S02` | `REG` | `63` | 2003-08-09 | 157 | +25.1420 | 3.5867 | 0.4471 | 0.5514 | 0.0149 |
| `S02` | `REG` | `81` | 1989-05-01 | 35 | +12.2347 | 5.2890 | 0.2843 | 0.6528 | 0.0448 |
| `S02` | `REG` | `81` | 1991-04-05 | 48 | +23.4295 | 5.3682 | 0.4787 | 0.5971 | 0.0050 |
| `S01` | `EC1` | `1+1+3` | 2007-02-15 | 33 | +44.9683 | 5.4143 | 0.4245 | 0.7056 | 0.0348 |
| `S01` | `EC1` | `1+1+3` | 2008-03-20 | 31 | +12.2574 | 4.6131 | 0.4184 | 0.5645 | 0.0050 |
| `S01` | `EC1` | `1+1+3` | 2008-05-03 | 61 | +67.8273 | 6.3797 | 0.3610 | 0.7707 | 0.0050 |
| `S01` | `EC1` | `1+1+3` | 2008-05-04 | 68 | +85.1021 | 8.7993 | 0.2059 | 0.8018 | 0.0050 |
| `S01` | `EC1` | `1+1+3` | 2010-01-26 | 35 | +51.0441 | 2.2182 | 0.3329 | 0.8154 | 0.0100 |
| `S01` | `EC1` | `1+1+3` | 2014-04-24 | 41 | +25.8609 | 6.7876 | 0.1219 | 0.6316 | 0.0100 |
| `S01` | `EC1` | `1+1+3` | 2014-04-29 | 127 | +76.5507 | 3.7259 | 0.1259 | 0.7118 | 0.0050 |
| `S01` | `EC1` | `1+1+3` | 2015-03-02 | 716 | +104.2390 | 2.9908 | 0.3447 | 0.5169 | 0.0050 |
| `S01` | `EC1` | `1+1+3` | 2015-03-19 | 155 | +81.0617 | 4.8120 | 0.4067 | 0.6523 | 0.0100 |
| `S01` | `EC1` | `1+1+3` | 2015-03-26 | 321 | +206.0776 | 2.5895 | 0.2658 | 0.7245 | 0.0050 |
| `S01` | `EC1` | `1+1+3` | 2015-04-10 | 141 | +158.5247 | 6.6817 | 0.4459 | 0.7970 | 0.0050 |
| `S01` | `EC1` | `1+1+3` | 2016-05-12 | 137 | +69.7109 | 4.0138 | 0.2901 | 0.6135 | 0.0100 |

## 7. Added after scoring

None of this is in the plan. It was added on review and does not change the planned verdict.

**Can the test find two tempos?** We planted two equally wide modes in cells of the real size and ran the same rule.

| Distance between the modes (`D`, in widths of one mode) | Share of slow calls on a date | Found, day averages removed | Found, single dates |
| ---: | --- | ---: | ---: |
| 3 | 0.5 | 22 of 108 | 18 of 179 |
| 3 | 0.2 to 0.8 | 5 of 108 | 13 of 179 |
| 3 | 0 to 1 | 0 of 108 | 5 of 179 |
| 4 | 0.5 | 55 of 108 | 75 of 179 |
| 4 | 0.2 to 0.8 | 21 of 108 | 67 of 179 |
| 4 | 0 to 1 | 1 of 108 | 41 of 179 |

With the real date sizes of `EC1 1+1+3`, modes 5 widths apart and four draws each (25 single dates per draw):

| Share of slow calls on a date | Found, dates pooled | Found, day averages removed | Single dates found, per draw |
| --- | ---: | ---: | --- |
| 0.5 | 4 of 4 | 4 of 4 | 21, 25, 22, 22 |
| 0.2 to 0.8 | 4 of 4 | 4 of 4 | 20, 21, 19, 24 |
| 0 to 1 | 4 of 4 | 1 of 4 | 17, 18, 19, 17 |

**Other random draws.** With 20 other bootstrap seeds the single-date count runs from 15 to 18 of 179, and 2 of the 20 reach 10% and would change the verdict. With 4,000 resamples it is 16 of 179: `REG` `81` on 1989-05-01 has `p = 0.062` there. Without `EC1 1+1+3` the planned count is 5 of 154.

**One whale on one date.** `EC1 1+1+3` by date and `IDN` (30 calls or more, `IDN` 0 left out). `IDN` is a name given to the call afterwards, not proof of who made it.

| Date | `IDN` | `n` | Two tempos (s) | `Delta_BIC` | `D` | `pi_min` | `p` | Fails on |
| --- | --- | ---: | --- | ---: | ---: | ---: | ---: | --- |
| 2009-01-31 | 5978 | 49 | 0.88 and 1.25 | +2.39 | 4.18 | 0.197 | 0.209 | `Delta_BIC`, `p` |
| 2010-02-12 | 5727 | 43 | 1.03 and 1.28 | -0.64 | 2.84 | 0.209 | 0.687 | `Delta_BIC`, `p` |
| 2010-03-04 | 5727 | 37 | 1.05 and 1.27 | -3.59 | 2.77 | 0.135 | 0.662 | `Delta_BIC`, `p` |
| 2014-04-29 | 5759 | 36 | 1.08 and 1.36 | +4.94 | 1.93 | 0.209 | 0.194 | `Delta_BIC`, `D`, `p` |
| 2014-04-29 | 6052 | 33 | 1.15 and 1.41 | +14.89 | 6.01 | 0.091 | 0.060 | `pi_min`, `p` |
| 2015-03-02 | 5586 | 270 | 0.82 and 1.08 | +9.02 | 2.82 | 0.250 | 0.045 | `Delta_BIC` |
| 2015-03-19 | 5151 | 52 | 0.84 and 1.26 | +40.11 | 6.14 | 0.404 | 0.005 | none |
| 2015-03-26 | 5151 | 147 | 0.93 and 1.27 | +148.12 | 2.66 | 0.306 | 0.005 | none |
| 2015-03-31 | 5560 | 105 | 0.99 and 1.24 | +25.40 | 4.24 | 0.064 | 0.368 | `pi_min`, `p` |
| 2015-04-10 | 5979 | 37 | 0.76 and 0.98 | -0.10 | 5.90 | 0.027 | 0.104 | `Delta_BIC`, `pi_min`, `p` |

## 8. Replay & Independent Verification

```sh
python3 -I experiments/within-type-tempo-bimodality/score.py --s02 "$D/S02/pacific_coda_data.csv" --s782m "$D/S782M/data_MedSpermWhales_AnalysedCodas.csv" --s01 "$D/S01/DominicaCodas.csv" --out experiments/within-type-tempo-bimodality/results.json
python3 -I experiments/within-type-tempo-bimodality/check.py --s02 "$D/S02/pacific_coda_data.csv" --s782m "$D/S782M/data_MedSpermWhales_AnalysedCodas.csv" --s01 "$D/S01/DominicaCodas.csv"
python3 -I experiments/within-type-tempo-bimodality/render_reports.py
```
