# Report: Repertoire Packing vs. Acoustic Expansion Across Pacific Sperm Whale Clans (`S02`)

- **Verdict:** `EXPANSION` (summary note: [`theories/current/clan-acoustic-packing.md`](../../theories/current/clan-acoustic-packing.md))
- **Frozen plan:** [`plan.md`](plan.md) (commit `a835006a81`)
- **Input:** [`S02`](../../SOURCES.md#s02-pacific-codas) (`pacific_coda_data.csv`, SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`)
- **Framing:** Exploratory reanalysis of familiar public catalogue `S02` ($n = 7$ Pacific clans); no discovery status or progress bar changes.

## Data Hygiene & Exact Deduplication

- Raw rows read: **24,237**
- Dropped (missing/NA metadata): **1,408**
- Dropped (invalid `nclicks`): **0**
- Dropped (invalid `year`): **0**
- Dropped (ICI range or tail check): **91**
- Dropped (exact duplicates): **725**
- Eligible exact-deduped rows kept: **22,013** across **7** named clans.

## Primary Result (`N = 500`, `B = 200`, `min_type_n = 5`, `n = 7` clans)

Within-same-`nclicks` exact Euclidean `(ln Duration, normalized ICI rhythm)` space:

| Estimand | Spearman `rho` | Exact 2-sided `p` (`5,040` perms) | Exact 1-sided `p` | Rarefaction-draw 95% CI | LOCO range (`n = 6`) | LOCO sign stability |
| --- | ---: | ---: | ---: | --- | --- | ---: |
| Crowding: `rho(K, mean_NND)` (predicts `< 0`) | `-0.2857` | `0.5560` | `0.2780` | `[-0.5225, +0.4148]` | `[-0.7143, +0.1429]` | 6/7 negative |
| Expansion: `rho(K, mean_Spread)` (predicts `> 0`) | `+0.7857` | `0.0480` | `0.0240` | `[+0.4636, +0.9374]` | `[+0.6571, +0.8857]` | 7/7 positive |
| Diagnostic: `rho(K, mean_MPD)` (predicts `> 0`) | `+0.7857` | `0.0480` | `0.0240` | `[+0.0727, +0.9191]` | — | — |

### Pre-registered Decision Gate Evaluation

- **Crowding support:** `False` — `full_sample_negative=False`, `loco_ge_6_of_7_negative=True`, `n300_negative=False`, `primary_p_two_sided_le_005=False`, `primary_rho_le_neg075=False`
- **Expansion support:** `True` — `full_sample_positive=True`, `loco_ge_6_of_7_positive=True`, `n300_positive=True`, `primary_p_two_sided_le_005=True`, `primary_rho_ge_pos075=True`

## Per-Clan Rarefaction Means (`N = 500`, `B = 200`, `min_type_n = 5`)

| Clan | Eligible codas | `K_rarefied` | `K_paired` | `mean_NND` | `mean_Spread` | `mean_MPD` | `Spread_rhythm_only` | `Spread_dur_within_k` | `NND_dur_overall` | `Spread_dur_overall` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `SH` | 4,555 | 29.14 | 27.54 | 0.2140 | 0.2839 | 0.4432 | 0.0999 | 0.2535 | 0.0295 | 0.3511 |
| `RI` | 1,726 | 26.70 | 26.45 | 0.3278 | 0.3506 | 0.5758 | 0.1128 | 0.3146 | 0.0523 | 0.3565 |
| `FP` | 2,477 | 24.36 | 24.07 | 0.2402 | 0.2691 | 0.4254 | 0.1300 | 0.2161 | 0.0467 | 0.3629 |
| `PALI` | 2,042 | 21.86 | 20.94 | 0.2864 | 0.2271 | 0.4038 | 0.0827 | 0.2030 | 0.0284 | 0.2065 |
| `SI` | 1,131 | 17.29 | 15.06 | 0.2251 | 0.2057 | 0.3483 | 0.0729 | 0.1861 | 0.0736 | 0.3552 |
| `REG` | 8,100 | 16.80 | 15.45 | 0.2535 | 0.2311 | 0.4047 | 0.0168 | 0.2291 | 0.0841 | 0.3968 |
| `PO` | 1,982 | 16.58 | 15.01 | 0.2945 | 0.2223 | 0.4010 | 0.0567 | 0.2081 | 0.0374 | 0.2527 |

## Acoustic Space Decomposition (`N = 500`, `B = 200`, `min_type_n = 5`)

| Metric | Spearman `rho` | Exact 2-sided `p` | Exact 1-sided `p` | Rarefaction-draw 95% CI |
| --- | ---: | ---: | ---: | --- |
| Within-`nclicks` rhythm-only `Spread` | `+0.8214` | `0.0341` | `0.0171` | `[+0.5996, +0.9275]` |
| Within-`nclicks` rhythm-only `NND` | `+0.3929` | `0.3956` | `0.8232` | `[+0.0905, +0.6310]` |
| Within-`nclicks` duration-only `Spread` | `+0.5714` | `0.2000` | `0.1000` | `[+0.1273, +0.8834]` |
| Within-`nclicks` duration-only `NND` | `-0.6786` | `0.1095` | `0.0548` | `[-0.8368, -0.0176]` |
| Overall 1D `ln Duration` `NND` | `-0.3214` | `0.4976` | `0.2488` | `[-0.8651, -0.0180]` |
| Overall 1D `ln Duration` `Spread` | `+0.0357` | `0.9635` | `0.4817` | `[-0.3576, +0.6432]` |
| Overall 1D `ln Duration` `Range` | `+0.1429` | `0.7825` | `0.3913` | `[-0.3190, +0.5407]` |

## Sensitivity Analyses

| Run | Clans (`n`) | `N_eff` | `min_type_n` | `rho_NND` (`p2`) | `rho_Spread` (`p2`) | `Spread_rhythm_only` (`p2`) | LOCO `mean_Spread` |
| --- | ---: | ---: | ---: | --- | --- | --- | --- |
| Primary (`N = 500`, `min = 5`) | 7 | 500 | 5 | `-0.2857` (`0.5560`) | `+0.7857` (`0.0480`) | `+0.8214` (`0.0341`) | `[+0.6571, +0.8857]` (7/7 > 0) |
| Rarefaction `N = 300`, `min = 5` | 7 | 300 | 5 | `+0.2143` (`0.6615`) | `+0.8571` (`0.0238`) | `+0.6429` (`0.1389`) | `[+0.7714, +0.9429]` (7/7 > 0) |
| Rarefaction `N = 500`, `min = 10` | 7 | 500 | 10 | `+0.0000` (`1.0000`) | `+0.7143` (`0.0881`) | `+0.6786` (`0.1095`) | `[+0.5429, +0.9429]` (7/7 > 0) |
| Full sample (unrarefied), `min = 5` | 7 | all | 5 | `+0.0721` (`0.8873`) | `+0.8829` (`0.0151`) | `+0.6667` (`0.1198`) | `[+0.8117, +0.9856]` (7/7 > 0) |
| Post-1993 (`year >= 1994`), `min = 5` | 6 | 500 | 5 | `+0.0857` (`0.9194`) | `+0.7714` (`0.1028`) | `+0.8286` (`0.0583`) | `[+0.6000, +0.9000]` (6/6 > 0) |
| Fine-grid (non-10ms), `min = 5` | 7 | 500 | 5 | `-0.1429` (`0.7825`) | `+0.7143` (`0.0881`) | `+0.8571` (`0.0238`) | `[+0.5429, +0.8857]` (7/7 > 0) |

Note on post-1993 sensitivity: excluded clans with `< 100` eligible rows after 1993: `PO` (0 rows).

## Post-Hoc Date Coverage & Dominant-Date Check

> **Post-hoc sensitivity (added in PR #4561 review; not part of the pre-registered decision gate).** Equal-coda rarefaction (`N = 500` codas/clan) equalizes total codas per clan but leaves within-clan date concentration intact.

| Clan | Eligible codas | Unique dates | Year span | Dominant date | Dominant-date codas | Dominant-date share |
| --- | ---: | ---: | --- | --- | ---: | ---: |
| `FP` | 2,477 | 27 | 1985–2014 | `2003-07-01` | 200 | 8.1% |
| `PALI` | 2,042 | 15 | 1993–2014 | `2013-02-11` | 348 | 17.0% |
| `PO` | 1,982 | 15 | 1978–1993 | `1987-04-16` | 442 | 22.3% |
| `REG` | 8,100 | 50 | 1985–2007 | `2000-04-09` | 1,959 | 24.2% |
| `RI` | 1,726 | 19 | 1985–2013 | `2007-05-26` | 207 | 12.0% |
| `SH` | 4,555 | 54 | 1985–2014 | `2000-10-03` | 772 | 16.9% |
| `SI` | 1,131 | 16 | 1987–2017 | `1999-03-15` | 177 | 15.6% |

`REG` has the largest single-date concentration: `2000-04-09` contributes **1,959 / 8,100** eligible codas (24.2%). Omitting `REG` on `2000-04-09` (leaving `6,141` `REG` codas) and repeating the seeded primary calculation (`N = 500`, `B = 200`, `min_type_n = 5`, `seed = 20261228`) yields (post-hoc):

| Post-hoc estimand (omit `REG` `2000-04-09`) | Spearman `rho` | Exact 2-sided `p` | Exact 1-sided `p` | Rarefaction-draw 95% CI | LOCO range (`n = 6`) | LOCO sign stability |
| --- | ---: | ---: | ---: | --- | --- | ---: |
| Crowding: `rho(K, mean_NND)` | `-0.1786` | `0.7131` | `0.3565` | `[-0.5229, +0.5234]` | `[-0.5429, +0.3143]` | 5/7 negative |
| Expansion: `rho(K, mean_Spread)` | `+0.8214` | `0.0341` | `0.0171` | `[+0.5583, +0.9550]` | `[+0.7143, +0.8857]` | 7/7 positive |
| Rhythm-only: `rho(K, Spread_rhythm_only)` | `+0.7500` | `0.0663` | `0.0331` | `[+0.5761, +0.8982]` | — | — |

## Leave-One-Clan-Out Detail (Primary `N = 500`, `min_type_n = 5`)

| Dropped clan | `rho(K, mean_NND)` (`n = 6`) | `rho(K, mean_Spread)` (`n = 6`) |
| --- | ---: | ---: |
| `FP` | `-0.2571` | `+0.6571` |
| `PALI` | `-0.3714` | `+0.7714` |
| `PO` | `-0.1429` | `+0.7714` |
| `REG` | `-0.2571` | `+0.8857` |
| `RI` | `-0.7143` | `+0.7143` |
| `SH` | `+0.1429` | `+0.7143` |
| `SI` | `-0.3714` | `+0.8857` |

## Limitations & Statistical Power

- **Small-$N$ clan power & rank sensitivity:** With $n = 7$ Pacific clans (5,040 exact permutations), two-sided exact permutation $p \le 0.05$ requires $|\rho| \ge 0.7857$ (`p = 0.0480`). Only the `fine_grid_min5` comparison differs from the primary run by a single adjacent rank swap (increasing `K`: `REG, PO, SI, PALI, FP, RI, SH` vs. primary `PO, REG, SI, PALI, FP, RI, SH`, with unchanged `mean_Spread` ranks), which shifts `rho_Spread` to `+0.7143` (`p = 0.0881`). By contrast, the stricter `min_type_n = 10` threshold changes multiple ranks in both `K` (increasing `K`: `SI, REG, PO, PALI, RI, FP, SH`) and `mean_Spread`, also giving `rho_Spread = +0.7143` (`p = 0.0881`).
- **Rarefaction CI interpretation:** Rarefaction-draw 95% intervals quantify subsampling stability across the `B = 200` draws at fixed $n = 7$ clans, not additional clan-level degrees of freedom.
- **Date concentration:** Equal-coda rarefaction does not balance recording dates within clans (see the post-hoc date-coverage table above); omitting the single largest clan-date (`REG` `2000-04-09`, `1,959/8,100` codas) gives post-hoc `rho_Spread = +0.8214` (`p = 0.0341`).
- **Clan-label circularity ([T-2419](../../theories/current/clan-name-leak.md)):** `S02` clan labels derive from repertoire-level coda clustering (Hersh et al. 2022). Independent non-acoustic clan assignments or out-of-Pacific clan catalogues are needed to test biological generality.
