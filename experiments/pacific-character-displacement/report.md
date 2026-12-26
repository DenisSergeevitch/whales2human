# Sympatric vs. Allopatric Acoustic Character Displacement Across Pacific Clans (`S02`)

- **Status:** Exploratory reanalysis of familiar public catalogue [S02](../../SOURCES.md#s02-pacific-codas) (`pacific_coda_data.csv`, SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`), **not** an independent biological replication (underlying Pacific recordings were previously used in [T-1709](../../theories/current/accent.md), [T-2419](../../theories/current/clan-name-leak.md), and Hersh et al. 2022).
- **Pre-registered plan:** [`plan.md`](plan.md) (frozen standalone in commit `512fea232`, full SHA `512fea23267512adaf9c43e700f6aa3b060671d1`, before any scoring or verification code was written or run).
- **Owner:** @lebedevilya with Antigravity · **Date:** 2026-12-26
- **Verdict:** **`NULL_OR_MIXED`** (neither primary metric reached the pre-registered $p_{\text{perm}} < 0.01$ threshold, and pre-registered controls attenuate or reverse the sign).

## Executive Summary

Across **17,453** eligible `4–8`-click codas (`621` `(grpvar, nclicks)` cells across `185` active `grpvar`s, `7` clans, `23` locations, `95` qualifying `(clan_A, clan_B, nclicks)` strata covering all `21` clan pairs, `10,670` sympatric and `21,234` allopatric cell pairs), sympatric Pacific sperm whale clans show **neither** statistically significant acoustic character displacement ($\Delta > 0$) **nor** robust local convergence ($\Delta < 0$) under the pre-registered within-clan `loc`-label permutation test (`B = 999`, seed `20261226`):

- **Primary tempo contrast:** $\Delta_{\text{tempo}} = -0.06244$ (mean sympatric `0.45140` vs. allopatric `0.51384`, `37.9%` of strata positive, equal-clan-pair `-0.06045`), within-clan `loc` permutation $p = 0.142$ ($z = -1.52$; `(clan, loc)` bootstrap 95% CI `[-0.10905, -0.02794]`).
- **Primary rhythm-shape contrast:** $\Delta_{\text{rhythm}} = -0.01497$ (mean sympatric `0.13070` vs. allopatric `0.14567`, `45.3%` of strata positive, equal-clan-pair `-0.01412`), within-clan `loc` permutation $p = 0.108$ ($z = -1.56$; `(clan, loc)` bootstrap 95% CI `[-0.02463, -0.00560]`).

All three pre-registered sensitivity controls explain why the modest negative primary point estimates do not establish local convergence:
1. **Year-difference matching (`<= 5.0` yr):** matching `9,155/10,670` sympatric pairs (`94` strata, mean year-gap mismatch `0.76` yr) collapses $\Delta_{\text{tempo}}$ to `-0.00503` ($p = 0.954$) and flips $\Delta_{\text{rhythm}}$ to `+0.00443` ($p = 0.781$).
2. **`GAL`-excluded sensitivity:** dropping `loc == "GAL"` (`9,188` rows, `51` strata, `245` sympatric vs. `4,301` allopatric pairs) sharpens tempo convergence to `-0.19111` ($p = 0.004$, rhythm `-0.01886`, $p = 0.220$), but outside `GAL` sympatric pairs are recorded far closer in calendar time (`mean_sym_dyear = 1.26` yr vs. `mean_allo_dyear = 8.70` yr), indicating strong expedition/era confounding.
3. **Shared non-identity coda-type guard (`T-2419` guard):** restricting to `33` shared non-identity coda types (`6,849` rows, `674` cells, `201` strata) removes the tempo effect (`-0.00910`, $p = 0.558$) and flips rhythm shape to weakly positive (`+0.00848`, $p = 0.095$, `61.2%` of strata positive). The negative primary rhythm point estimate therefore reflects cross-type repertoire composition rather than within-type convergence.

## Data Hygiene (`S02`)

| Filter step | Count |
| --- | ---: |
| Total CSV rows | 24,237 |
| Dropped: missing/invalid `clan_name`, `loc`, or `grpvar` | 682 |
| Dropped: `nclicks` outside `4–8` | 5,928 |
| Dropped: invalid `year` or ISO `date` | 12 |
| Dropped: invalid or out-of-range ICI (`(0.02, 3.0]` s or non-zero trailing ICI) | 62 |
| Dropped: exact duplicate rows | 100 |
| **Eligible codas** | **17,453** |
| Unique clans / locations / `grpvar`s / dates | 7 / 23 / 190 / 193 |

## Primary & Sensitivity Results (generated directly from [`results.json`](results.json))

| Analysis | Strata (clan pairs) | Sym / Allo pairs | `Delta_tempo` (`p_perm`) | `% strata > 0` (tempo) | `Delta_rhythm` (`p_perm`) | `% strata > 0` (rhythm) | Mean `dyear` (sym / allo) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Primary (`nclicks` 4–8)** | 95 (21) | 10,670 / 21,234 | `-0.06244` (`0.142`) | 37.9% | `-0.01497` (`0.108`) | 45.3% | 13.93 / 11.07 |
| Year-difference matched (`<= 5.0` yr) | 94 (—) | 9,155 matched / 10,670 | `-0.00503` (`0.954`) | 47.9% | `+0.00443` (`0.781`) | 57.4% | gap 0.76 yr |
| `GAL`-excluded (`loc != "GAL"`) | 51 (16) | 245 / 4,301 | `-0.19111` (`0.004`) | 17.6% | `-0.01886` (`0.220`) | 45.1% | 1.26 / 8.70 |
| Shared non-identity coda-type guard (`33` types) | 201 (21) | 1,721 / 4,533 | `-0.00910` (`0.558`) | 44.8% | `+0.00848` (`0.095`) | 61.2% | 11.86 / 10.78 |

*Note on permutation vs. bootstrap:* The primary `(clan, loc)`-stratified `grpvar` bootstrap (`B = 999`) yields 95% CIs of `[-0.10905, -0.02794]` (tempo) and `[-0.02463, -0.00560]` (rhythm), which exclude zero because bootstrap resampling holds each `grpvar`'s site label fixed (capturing sampling error within the realized site map). The pre-registered within-clan `loc`-label permutation test explicitly tests whether sympatry itself differs from random site assignment (tempo null 95% interval `[-0.07939, +0.07927]`, $p = 0.142$; rhythm null 95% interval `[-0.01939, +0.01811]`, $p = 0.108$).

## Per-Click-Count Breakdown (Primary)

| `nclicks` | Strata | Sym pairs | Allo pairs | `Delta_tempo` | `% strata > 0` (tempo) | `Delta_rhythm` | `% strata > 0` (rhythm) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 4 | 21 | 1,529 | 4,795 | `-0.01991` | 42.9% | `-0.02601` | 33.3% |
| 5 | 21 | 3,509 | 6,583 | `-0.05497` | 42.9% | `-0.00921` | 57.1% |
| 6 | 21 | 2,714 | 5,361 | `-0.12797` | 23.8% | `-0.01984` | 47.6% |
| 7 | 21 | 1,802 | 3,449 | `-0.00383` | 42.9% | `-0.00444` | 47.6% |
| 8 | 11 | 1,116 | 1,046 | `-0.14469` | 36.4% | `-0.01574` | 36.4% |

## Per-Clan-Pair Heterogeneity (All 21 Clan Pairs)

A central finding of this reanalysis is strong **per-clan-pair heterogeneity** that cancels in the Pacific-wide average. Every clan pair involving `RI` shows large negative primary tempo contrasts (`-0.134` to `-0.259`) and mostly negative rhythm contrasts (up to `-0.091` for `REG-RI`), which intensify when `GAL` is excluded (`-0.363` to `-0.514` in tempo) but largely disappear inside shared non-identity coda types. In contrast, `SH` paired with `PO`, `REG`, and `SI` shows positive primary tempo contrasts (`+0.116` to `+0.169`) and positive rhythm contrasts (`+0.009` to `+0.016`).

| Clan pair | Primary strata (sym/allo) | Primary `Delta_tempo` | Primary `Delta_rhythm` | `GAL`-excl `Delta_tempo` | `GAL`-excl `Delta_rhythm` | Shared-type `Delta_tempo` | Shared-type `Delta_rhythm` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `FP-PALI` | 4 (230/680) | `-0.11167` | `-0.00300` | `-0.04361` | `-0.00388` | `-0.06022` | `-0.02151` |
| `FP-PO` | 4 (276/771) | `-0.01223` | `-0.00270` | `-0.24730` | `+0.02614` | `-0.03683` | `-0.00431` |
| `FP-REG` | 4 (757/2026) | `+0.03553` | `-0.02083` | `-0.00910` | `-0.01380` | `+0.08808` | `+0.01720` |
| `FP-RI` | 4 (85/1103) | `-0.25923` | `+0.01213` | `-0.37234` | `+0.05301` | `-0.09944` | `+0.00967` |
| `FP-SH` | 4 (318/2102) | `+0.03242` | `-0.00346` | `-0.00296` | `-0.01127` | `+0.00209` | `+0.01684` |
| `FP-SI` | 4 (219/640) | `+0.05835` | `-0.00509` | `-0.15797` | `-0.07943` | `-0.06113` | `+0.03513` |
| `PALI-PO` | 5 (524/205) | `-0.15183` | `+0.01347` | — | — | `-0.13414` | `+0.00325` |
| `PALI-REG` | 5 (1431/582) | `-0.01762` | `-0.00948` | — | — | `+0.03417` | `+0.01924` |
| `PALI-RI` | 5 (113/646) | `-0.13435` | `-0.06790` | — | — | `-0.01482` | `+0.01299` |
| `PALI-SH` | 5 (425/1095) | `-0.08218` | `+0.01324` | `-0.17029` | `+0.07146` | `-0.00863` | `+0.01292` |
| `PALI-SI` | 4 (302/163) | `-0.04010` | `+0.01223` | `-0.03297` | `-0.00769` | `-0.10903` | `+0.00807` |
| `PO-REG` | 5 (1817/625) | `-0.02643` | `-0.00075` | — | — | `+0.03672` | `-0.01411` |
| `PO-RI` | 5 (136/693) | `-0.25687` | `-0.08286` | `-0.40061` | `-0.08992` | `-0.04073` | `+0.01098` |
| `PO-SH` | 5 (512/1148) | `+0.11620` | `+0.01635` | `+0.02264` | `+0.07142` | `+0.02175` | `+0.03214` |
| `PO-SI` | 5 (372/163) | `-0.02413` | `+0.00124` | `-0.16580` | `-0.00561` | `-0.00868` | `-0.00044` |
| `REG-RI` | 5 (337/1880) | `-0.21213` | `-0.09114` | `-0.47341` | `-0.13121` | `+0.06520` | `+0.00848` |
| `REG-SH` | 5 (1346/3104) | `+0.16092` | `+0.00946` | `-0.10971` | `+0.01233` | `+0.02844` | `-0.00475` |
| `REG-SI` | 4 (884/419) | `-0.07480` | `+0.01548` | — | — | `-0.09063` | `-0.00578` |
| `RI-SH` | 5 (130/1735) | `-0.22560` | `-0.03821` | `-0.51450` | `-0.07831` | `-0.06731` | `-0.00443` |
| `RI-SI` | 4 (96/531) | `-0.21301` | `-0.07443` | `-0.36282` | `-0.10766` | `-0.01166` | `-0.00578` |
| `SH-SI` | 4 (360/923) | `+0.16927` | `+0.00976` | `+0.17826` | `+0.08086` | `+0.05887` | `+0.03283` |

## Extreme Strata (Counterexamples in Primary Analysis)

| Direction | Stratum `(clan_A-clan_B, nclicks)` | Sym / Allo pairs | `Delta_tempo` | `Delta_rhythm` | Mean `dyear` (sym / allo) |
| --- | --- | ---: | ---: | ---: | ---: |
| Most convergent tempo | `RI-SI`, 6-click | 11 / 154 | `-0.53996` | `-0.06094` | 9.8 / 8.1 |
| Most convergent tempo | `PO-RI`, 6-click | 15 / 210 | `-0.53496` | `-0.10821` | 1.3 / 17.4 |
| Most convergent tempo | `REG-RI`, 6-click | 34 / 551 | `-0.49964` | `-0.09599` | 2.6 / 14.6 |
| Most displaced tempo | `FP-SI`, 7-click | 6 / 30 | `+0.28122` | `+0.02543` | 13.0 / 7.1 |
| Most displaced tempo | `REG-SH`, 6-click | 340 / 713 | `+0.24980` | `-0.01289` | 22.6 / 12.4 |
| Most displaced tempo | `FP-REG`, 7-click | 126 / 402 | `+0.23995` | `+0.00530` | 16.1 / 11.2 |
| Most convergent rhythm | `REG-RI`, 5-click | 161 / 574 | `-0.24831` | `-0.11841` | 9.3 / 13.6 |
| Most convergent rhythm | `RI-SI`, 4-click | 41 / 211 | `-0.03612` | `-0.11774` | 9.0 / 9.2 |
| Most convergent rhythm | `PALI-RI`, 4-click | 40 / 212 | `-0.11180` | `-0.10941` | 16.2 / 8.4 |
| Most displaced rhythm | `FP-RI`, 7-click | 6 / 114 | `-0.33674` | `+0.06198` | 12.0 / 9.3 |
| Most displaced rhythm | `PO-SH`, 5-click | 156 / 354 | `+0.20304` | `+0.05356` | 21.2 / 14.4 |
| Most displaced rhythm | `SH-SI`, 5-click | 121 / 287 | `+0.20840` | `+0.05316` | 14.9 / 9.1 |

## Limitations & Competing Explanations

1. **Exploratory reanalysis of a familiar catalogue:** `S02` has been analyzed extensively in this repository (`T-1709`, `T-2419`) and in Hersh et al. (2022). This test does not constitute an independent biological replication.
2. **Repertoire-level clan-label circularity ([T-2419](../../theories/current/clan-name-leak.md)):** `S02` clan labels are assigned from repertoire-level coda clustering. The shared non-identity coda-type guard (`33` types) removes cross-type repertoire composition effects (and eliminates the primary negative rhythm and tempo signals), but cannot remove repertoire-level clan-assignment circularity without independent photo-ID clan assignments.
3. **Geographic and temporal confounding (`GAL` vs. non-`GAL`):** `GAL` contributes 47.4% of eligible codas (`8,265/17,453`) and spans multiple decades (`mean_sym_dyear = 13.93` yr overall), whereas outside `GAL` sympatric pairs are mostly from the same field expedition (`mean_sym_dyear = 1.26` yr vs. `8.70` yr allopatric). Matching on calendar-year difference collapses both primary contrasts to near zero.
4. **Lack of caller IDs and acoustic calibration:** `S02` lacks individual whale IDs, recording-equipment calibration, and behavioral context across its 1978–2017 span.
5. **Next step:** Test sympatric vs. allopatric vocal divergence on independent, photo-ID-assigned social units with matched recording eras and calibrated hydrophone recordings.

## Reproduce & Independent Verification

Python 3.11+, standard library only. Obtain `pacific_coda_data.csv` ([S02](../../SOURCES.md#s02-pacific-codas), SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`) separately outside the checkout:

```sh
python3 -I experiments/pacific-character-displacement/score.py \
  --s02 "$D/S02/pacific_coda_data.csv" \
  --out experiments/pacific-character-displacement/results.json

python3 -I experiments/pacific-character-displacement/check.py \
  --s02 "$D/S02/pacific_coda_data.csv"
```

`check.py` has zero imports from `score.py` and independently verifies the SHA-256 checksum, row hygiene, all primary and sensitivity metrics, permutation nulls, bootstrap CIs, and pre-registered verdict (`PASS`).
