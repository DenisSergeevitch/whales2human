# T-3545 · Clans recorded at the same Pacific place compared with clans recorded apart (`S02`)

- **Status:** exploratory reanalysis of a familiar public catalogue, [S02](../../SOURCES.md#s02-pacific-codas). Not a replication.
- **Plan:** [`plan.md`](plan.md), committed alone in `512fea232` (`512fea23267512adaf9c43e700f6aa3b060671d1`) before any scoring or checking code was written or run.
- **Owner:** @lebedevilya with Antigravity, corrected with an AI agent · 26 December 2026, revised 27 December after a review
- **Registered verdict: `NULL_OR_MIXED`.** Neither main score reached p < .01. The verdict and all planned numbers are unchanged by the revision.

## Summary

Clans recorded at the same place, 97.7% of the pairs from the Galápagos, lean towards being more alike. The planned test does not show it: tempo `-0.06244` (p = .142), rhythm `-0.01497` (p = .108). **Of the three planned controls, two shrink the lean and one strengthens it:**

1. **Gap between recording years matched (`<= 5.0` yr):** 9,155 of 10,670 same-place pairs. Tempo `-0.00503` (p = .954), rhythm `+0.00443` (p = .781). These p values say little, because the shuffles do not centre on zero ([below](#added-after-scoring)).
2. **Without the Galápagos (`GAL`):** tempo grows from `-0.06244` to `-0.19111` (p = .004) and rhythm from `-0.01497` to `-0.01886` (p = .220). It rests on 245 same-place pairs. These are 1.26 years apart on average and the others 8.70, which may explain part of it.
3. **Only the `33` coda types that several clans use:** tempo `-0.00910` (p = .558), rhythm `+0.00848` (p = .095). So part of the lean in the main score may come from which coda types a repertoire holds.

In the plan and the tables, "sympatric" (sym) means recorded at the same place (`loc`), and "allopatric" (allo) at different places. Neither says that whales met. A negative number means more alike at the same place.

## Note of 27 December 2026 on the plan

The plan is not edited. Read it with these corrections.

- "Sympatry" there means the same `loc` code. 6,270 of the 10,670 same-place pairs were recorded more than 10 years apart.
- The control for "recording era" matches the **gap** between the two recording years of a pair, not the years themselves. Two pairs from different decades can be matched.
- Its p value counts shuffles at least as far from zero as the observed number. That works only if the shuffles centre on zero. For this control they do not.
- Its tie rule, the first pair in the sorted list, decides most matches.
- The shuffle and the bootstrap treat repertoires as independent. Most are single recording days, and many share clan, place and year.
- "Pacific" is mostly the Galápagos here.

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
| Of these, in the 185 repertoires and 72 groups scored (5 or more codas of one click count) | 16,888 |
| Unique clans / locations / `grpvar`s / dates | 7 / 23 / 190 / 193 |

## Planned Results (from [`results.json`](results.json))

| Analysis | Strata (clan pairs) | Sym / Allo pairs | `Delta_tempo` (`p_perm`) | `% strata > 0` (tempo) | `Delta_rhythm` (`p_perm`) | `% strata > 0` (rhythm) | Mean `dyear` (sym / allo) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Primary (`nclicks` 4–8)** | 95 (21) | 10,670 / 21,234 | `-0.06244` (`0.142`) | 37.9% | `-0.01497` (`0.108`) | 45.3% | 13.93 / 11.07 |
| Year-difference matched (`<= 5.0` yr) | 94 (—) | 9,155 matched / 10,670 | `-0.00503` (`0.954`) | 47.9% | `+0.00443` (`0.781`) | 57.4% | gap 0.76 yr |
| `GAL`-excluded (`loc != "GAL"`) | 51 (16) | 245 / 4,301 | `-0.19111` (`0.004`) | 17.6% | `-0.01886` (`0.220`) | 45.1% | 1.26 / 8.70 |
| Shared non-identity coda-type guard (`33` types) | 201 (21) | 1,721 / 4,533 | `-0.00910` (`0.558`) | 44.8% | `+0.00848` (`0.095`) | 61.2% | 11.86 / 10.78 |

*Intervals:* the planned bootstrap over repertoires gives 95% intervals of `[-0.10905, -0.02794]` (tempo) and `[-0.02463, -0.00560]` (rhythm) for the main score. They leave out zero, but they are probably too narrow: repertoires of one clan, place and year are drawn as if they were independent. The shuffles of the places give 95% ranges of `[-0.07939, +0.07927]` (tempo) and `[-0.01939, +0.01811]` (rhythm), and both scores lie inside. Mean distances, same place against different places: tempo `0.45140` and `0.51384`, rhythm `0.13070` and `0.14567`. With every clan pair counted once the scores are `-0.06045` and `-0.01412`.

Same-place pairs in the main score, by place: `GAL` 10,421 (97.7%), `CHL_N` 119, `TON` 60, `ECU` 37, `PNG` 17, `PER` 10, `MNP` 2, `MID` 2, `KIR` 2.

## Added after scoring

All of this was added after scoring, on 27 December 2026. It is in [`added.py`](added.py) and [`added.json`](added.json). It does not change the verdict. "p" is the planned one, |shuffle| >= |observed|. "p centre" measures both from the mean of the shuffles. "Groups" shuffles whole groups of one clan, place and year: 72 for the 185 repertoires, 46 for the 82 without `GAL`.

| Data and score | Shuffled | Tempo | Null mean | z | p | p centre | Rhythm | Null mean | z | p | p centre |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| All, as planned | Repertoires | `-0.0624` | `+0.0006` | -1.52 | .142 | .140 | `-0.0150` | `-0.0000` | -1.56 | .108 | .108 |
| All, as planned | Groups | `-0.0624` | `-0.0093` | -0.93 | .304 | .416 | `-0.0150` | `-0.0034` | -0.99 | .242 | .371 |
| All, year gap matched, planned ties | Repertoires | `-0.0050` | `+0.0413` | -1.78 | .954 | .068 | `+0.0044` | `+0.0095` | -0.72 | .781 | .478 |
| All, year gap matched, planned ties | Groups | `-0.0050` | `+0.0423` | -1.00 | .950 | .348 | `+0.0044` | `+0.0119` | -0.82 | .824 | .435 |
| All, year gap matched, ties averaged | Repertoires | `-0.0164` | `-0.0019` | -0.67 | .457 | .501 | `-0.0017` | `-0.0004` | -0.23 | .757 | .798 |
| All, year gap matched, ties averaged | Groups | `-0.0164` | `+0.0061` | -0.49 | .784 | .691 | `-0.0017` | `+0.0021` | -0.46 | .850 | .659 |
| Without `GAL`, as planned | Repertoires | `-0.1911` | `-0.0000` | -2.31 | .004 | .004 | `-0.0189` | `+0.0003` | -1.30 | .220 | .210 |
| Without `GAL`, as planned | Groups | `-0.1911` | `-0.0492` | -1.58 | .030 | .083 | `-0.0189` | `-0.0098` | -0.59 | .335 | .608 |
| Without `GAL`, year gap matched, planned ties | Repertoires | `-0.0951` | `+0.0556` | -2.56 | .270 | .009 | `+0.0035` | `+0.0038` | -0.02 | .809 | .990 |
| Without `GAL`, year gap matched, planned ties | Groups | `-0.0951` | `+0.0368` | -1.91 | .240 | .047 | `+0.0035` | `+0.0008` | 0.18 | .830 | .869 |
| Without `GAL`, year gap matched, ties averaged | Repertoires | `-0.0551` | `+0.0014` | -1.29 | .192 | .181 | `+0.0082` | `-0.0020` | 0.89 | .491 | .372 |
| Without `GAL`, year gap matched, ties averaged | Groups | `-0.0551` | `-0.0079` | -0.73 | .406 | .493 | `+0.0082` | `-0.0057` | 1.01 | .578 | .327 |
| Without June 1992 to April 1993, as planned | Repertoires | `-0.0659` | `-0.0008` | -1.42 | .154 | .160 | `-0.0153` | `-0.0005` | -1.44 | .142 | .158 |

- **Ties.** In the planned match 7,741 of 9,155 same-place pairs (85%) had several other pairs at the same smallest year gap. The rule took the first in the list. That left 539 different pairs, one used 369 times. Without `GAL` it is 227 of 240, 68 different pairs, one used 24 times. "Ties averaged" takes the mean of all tied pairs. The shuffles then centre close to zero.
- **Without `GAL`.** With the year gap matched, tempo is `-0.0951` by the planned tie rule and `-0.0551` with ties averaged, against `-0.1911` before. The first has p = .009 from the centre, the second .181. The result depends on how ties are treated.
- **Groups.** For the main tempo score p goes from .142 to .304, without `GAL` from .004 to .030.
- **Coarse timing.** In the 1,329 eligible codas of June 1992 to April 1993, 4,409 of 5,770 gaps (76.4%) stand on steps of 12.5 ms, rounded up to 5 ms. In the other 16,124 it is 4,293 of 74,306 (5.8%). Counted are all gaps of the eligible codas: named clans, 4 to 8 clicks, no duplicates. A gap, rounded to 0.1 ms, is on a step if 0 or 15 ms are left after division by 25 ms. An earlier version said 77% and 6%, from codas that were not all eligible. See also [#3399](https://github.com/DenisSergeevitch/whales2human/pull/3399), open.

## Per-Click-Count Breakdown (Primary)

| `nclicks` | Strata | Sym pairs | Allo pairs | `Delta_tempo` | `% strata > 0` (tempo) | `Delta_rhythm` | `% strata > 0` (rhythm) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 4 | 21 | 1,529 | 4,795 | `-0.01991` | 42.9% | `-0.02601` | 33.3% |
| 5 | 21 | 3,509 | 6,583 | `-0.05497` | 42.9% | `-0.00921` | 57.1% |
| 6 | 21 | 2,714 | 5,361 | `-0.12797` | 23.8% | `-0.01984` | 47.6% |
| 7 | 21 | 1,802 | 3,449 | `-0.00383` | 42.9% | `-0.00444` | 47.6% |
| 8 | 11 | 1,116 | 1,046 | `-0.14469` | 36.4% | `-0.01574` | 36.4% |

## By Clan Pair (All 21, Descriptive)

This table only describes the clan pairs. Every pair with `RI` has a negative tempo score (`-0.134` to `-0.259`), larger without `GAL` (`-0.363` to `-0.514`) and mostly smaller within shared coda types. `SH` with `PO`, `REG` and `SI` is positive (`+0.116` to `+0.169`). The plan has no test for such differences. *Added after scoring:* the spread (SD) of the 21 scores is larger than in most shuffles, p = .063 for tempo and .036 for rhythm, and p = .364 and .160 when whole groups are shuffled. That is above the .01 of the plan.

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

## Limits

1. **A familiar catalogue.** `S02` was studied by Hersh et al. (2022) and in many pages here. This is not a replication.
2. **Clans were named from their codas** ([T-2419](../../theories/current/clan-name-leak.md)). The run with shared coda types cannot remove this. It needs clans named from photographs.
3. **Mostly one place.** `GAL` gives 97.7% of the same-place pairs and 47.4% of the codas (`8,265/17,453`).
4. **The same place is not the same time.** 6,270 same-place pairs are more than 10 years apart, 11 of them outside `GAL`.
5. **Few independent groups.** See the runs with whole groups above.
6. **No callers, no calibrated recorders,** and coarse timing in June 1992 to April 1993.
7. **What would settle it:** groups known from photographs, two clans at one place in the same season and apart in the same years, with the same equipment, at several places outside the Galápagos.

## How to repeat

Commands, expected output and running times are in [experiments/README.md](../README.md#t-3545--clans-recorded-at-the-same-pacific-place). [`check.py`](check.py) is a second implementation by the same agent, with the same seed and the same tie rule. It shows that the numbers can be repeated, and is no outside review of the method. [`added_check.py`](added_check.py) counts the scores of the added runs again from the CSV, also by the same agent. It does not repeat their shuffles.
