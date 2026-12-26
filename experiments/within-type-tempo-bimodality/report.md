# Within-Type Tempo Bimodality Across Three Oceans (`S02`, `S782M`, `S01`)

- **Pre-registered verdict:** `UNIMODAL_RUBATO` → [`theories/failed/within-type-tempo-bimodality.md`](../../theories/failed/within-type-tempo-bimodality.md)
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

## 2. Overall & Per-Ocean Summary

Across **108** qualifying primary `(Catalogue, Cohort, CodaType)` cells (`n >= 50` calls across `>= 5` dates with `>= 3` calls/date):
- **Primary (`WITHIN_DATE_DEMEANED`):** **0 / 108** (`0.00%`) genuinely bimodal across **0 / 3** oceans. Median `Delta_BIC = -0.8731`, median Sarle `BC = 0.3194`.
- **Secondary (`POOLED_RAW`, matched calls/dates):** **7 / 108** (`6.48%`) appear bimodal when dates are pooled. Median `Delta_BIC = +1.1290`, median Sarle `BC = 0.3723`, median between-date variance share `R^2_date = 0.3413` (`34.13%`).
- **Within-single-date guard (`SINGLE_DATE`, `n >= 30`):** **17 / 179** (`9.50%`) genuinely bimodal.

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

In `S02`, **4 of 5** bimodal single-date cells were recorded in `year <= 1993`, leaving only **1 / 63** (`1.59%`) in post-1993 fine-grid Pacific data.

## 4. Pooled-Raw Bimodal Cells That Collapse After Within-Date Demeaning

| Catalogue | Cohort | CodaType | `n` | Dates | `R^2_date` | Raw `Delta_BIC` | Raw `D` | Raw `p` | Demeaned `Delta_BIC` | Demeaned `D` | Demeaned `p` |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `S02` | `FP` | `49` | 100 | 6 | 0.6378 | +45.8225 | 5.0265 | 0.0100 | -0.2933 | 0.2724 | 0.0448 |
| `S02` | `PO` | `89` | 184 | 10 | 0.5760 | +56.5837 | 2.3665 | 0.0050 | +29.1850 | 1.0036 | 0.2040 |
| `S02` | `REG` | `81` | 589 | 39 | 0.2774 | +42.3014 | 3.0792 | 0.0448 | -10.2265 | 2.0721 | 0.3085 |
| `S02` | `RI` | `47` | 76 | 9 | 0.5147 | +20.8954 | 3.7547 | 0.0050 | -12.4000 | 0.2199 | 0.4279 |
| `S01` | `EC1` | `1+1+3` | 3565 | 62 | 0.3249 | +828.1172 | 3.5812 | 0.0050 | +140.5554 | 0.5701 | 0.3333 |
| `S01` | `EC1` | `9i` | 97 | 17 | 0.5069 | +18.6909 | 4.5035 | 0.0199 | -1.2291 | 1.0042 | 0.6915 |
| `S01` | `EC2` | `5R3` | 623 | 6 | 0.1184 | +72.5867 | 3.0844 | 0.0398 | +20.8506 | 1.0008 | 0.1741 |

## 5. Top 10 Within-Date Demeaned Cells by `Delta_BIC` (Scale Mixtures, Not Separated Modes)

Even when `Delta_BIC` is large on within-date demeaned residuals, Ashman's `D` stays far below `2.0` and Sarle's `BC` stays below `5/9 = 0.5556`: the 2-component GMM fits a narrow core plus heavier tails around the same center rather than two separated modes.

| Catalogue | Cohort | CodaType | `n` | Dates | `Delta_BIC` | Ashman `D` | `pi_min` | Sarle `BC` | Silverman `p` | Bimodal? |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `S01` | `EC1` | `5R1` | 1507 | 67 | +257.8314 | 0.2701 | 0.2296 | 0.1329 | 0.7662 | `False` |
| `S02` | `REG` | `51` | 1168 | 49 | +182.3216 | 0.1414 | 0.3128 | 0.2093 | 0.9552 | `False` |
| `S02` | `SH` | `313` | 353 | 29 | +162.4866 | 0.6152 | 0.1344 | 0.4322 | 0.1045 | `False` |
| `S02` | `REG` | `71` | 492 | 39 | +150.6421 | 0.0041 | 0.2577 | 0.1673 | 0.0050 | `False` |
| `S01` | `EC1` | `1+1+3` | 3565 | 62 | +140.5554 | 0.5701 | 0.2220 | 0.3711 | 0.3333 | `False` |
| `S02` | `FP` | `35` | 152 | 7 | +119.3164 | 0.0601 | 0.0889 | 0.2323 | 0.0050 | `False` |
| `S02` | `RI` | `45` | 310 | 17 | +93.6767 | 0.6582 | 0.2289 | 0.4150 | 0.8308 | `False` |
| `S02` | `REG` | `59` | 705 | 16 | +66.2330 | 1.1569 | 0.3432 | 0.3969 | 0.1741 | `False` |
| `S02` | `SH` | `33` | 459 | 20 | +50.2611 | 4.1318 | 0.0071 | 0.2542 | 0.0249 | `False` |
| `S02` | `SI` | `33` | 99 | 8 | +47.2893 | 1.0330 | 0.1044 | 0.5366 | 0.3035 | `False` |

## 6. Single-Date Bimodal Cells (`n >= 30`)

Across all `179` single-date cells, `17` (`9.50%`) pass the joint bimodality criteria: `0/18` in `S782M`, `5/106` in `S02` (`1/63` post-1993 fine-grid), and `12/55` in `S01` — where **all `12/12` bimodal `S01` single-date cells** belong to a single coda type (`EC1 1+1+3`).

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

## 7. Replay & Independent Verification

```sh
python3 -I experiments/within-type-tempo-bimodality/score.py --s02 "$D/S02/pacific_coda_data.csv" --s782m "$D/S782M/data_MedSpermWhales_AnalysedCodas.csv" --s01 "$D/S01/DominicaCodas.csv" --out experiments/within-type-tempo-bimodality/results.json
python3 -I experiments/within-type-tempo-bimodality/check.py --s02 "$D/S02/pacific_coda_data.csv" --s782m "$D/S782M/data_MedSpermWhales_AnalysedCodas.csv" --s01 "$D/S01/DominicaCodas.csv"
```
