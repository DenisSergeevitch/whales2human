# T-5913 · Does within-coda log-ICI quadratic curvature (`5 <= n <= 10`) show a consistent cross-ocean sign beyond the terminal gap?

**Not consistent across oceans or interior gaps (`HETEROGENEOUS_OR_TERMINAL_ONLY_OR_NULL`):** across the 12 non-overlapping primary cohorts (`23,865` unique codas, `5 <= n <= 10`), orthogonal log-ICI quadratic curvature fails the pre-registered cross-ocean and interior-persistence gates. Full-coda curvature (`kappa_full`) shows extreme heterogeneity (`mu_RE = +0.07694`, normal RE CI `[+0.01066, +0.14323]`, **Hartung-Knapp 95% CI `[-0.03557, +0.18946]`, `p_HK = 0.1605`**, `Q = 1536.32`, `I^2 = 99.3%`; `6` `U_SHAPED` vs. `3` `INVERTED_U`), and excluding the terminal gap collapses interior-only curvature (`kappa_int`) to null (`mu_RE = +0.01526`, RE CI `[-0.02618, +0.05671]`, **HK 95% CI `[-0.05923, +0.08975]`, `p_HK = 0.6608`**).

- **Owner:** @lebedevilya with Antigravity · **Date:** 2027-01-02 · **Frozen plan:** [`plan.md`](../../experiments/coda-interval-curvature/plan.md) (`b3bca8492` / `b3bca8492b5f87a618cd9fb0fb503f803cd1d4b5`)
- **Report & code:** [`report.md`](../../experiments/coda-interval-curvature/report.md) · [`results.json`](../../experiments/coda-interval-curvature/results.json) · [`inputs.sha256`](../../experiments/coda-interval-curvature/inputs.sha256) · [`score.py`](../../experiments/coda-interval-curvature/score.py) · [`check.py`](../../experiments/coda-interval-curvature/check.py) · [`render_docs.py`](../../experiments/coda-interval-curvature/render_docs.py)
- **Parents:** [T-1762](../current/rhythm-universals.md), [T-2471](interior-coda-deceleration.md), [T-5002](../current/coda-duration-allometry.md), [T-5003](terminal-gap-ratio-scaling.md).
- **Stage / scope:** Exploratory reanalysis of five familiar public catalogues ([S02](../../SOURCES.md#s02-pacific-codas) Hersh et al. 2022, [S782M](../../SOURCES.md#s782m-mediterranean-dialects) **Hersh et al. 2026 and the Balearic and Hellenic survey teams, CC BY-SA 4.0** — all 33 `T-3340` second copies excluded in primary clean cohort, [S01](../../SOURCES.md#s01-dominica-dialogues) Sharma et al. 2024 & DSWP, [S03](../../SOURCES.md#s03-galapagos-codas) Beguš 2026, and [S19A](../../SOURCES.md#s19a-retagged-deployment) **Maor Assayag, Shane Gero, Orr Paradise & Roee Diamant 2026**, *Bioacoustics* & DSWP with `Focal` strictly as table-level annotation role). Zero listener or semantic claim; `README.md` discovery table and `assets/progress.json` unchanged.

## Cross-Ocean Meta-Analysis, Hartung-Knapp & Sensitivities

| Analysis | Endpoint | `k` | U / Inv-U / NULL | RE mean [95% RE CI] | HK 95% CI | `p_HK` | `I^2` |
| --- | --- | ---: | --- | --- | --- | ---: | ---: |
| Primary (`5 <= n <= 10`) | Full | 12 | 6 / 3 / 3 | `+0.07694` `[+0.01066, +0.14323]` | `[-0.03557, +0.18946]` | `0.1605` | `99.3%` |
| Primary (`5 <= n <= 10`) | Interior | 12 | 5 / 4 / 3 | `+0.01526` `[-0.02618, +0.05671]` | `[-0.05923, +0.08975]` | `0.6608` | `97.4%` |
| `S02_FINE_GRID` | Full | 12 | 6 / 3 / 3 | `+0.07123` `[+0.00674, +0.13571]` | `[-0.04229, +0.18474]` | `0.1947` | `99.2%` |
| `S02_FINE_GRID` | Interior | 12 | 5 / 4 / 3 | `+0.01153` `[-0.02948, +0.05254]` | `[-0.06348, +0.08653]` | `0.7415` | `97.4%` |
| `S02_POST1993` | Full | 11 | 5 / 3 / 3 | `+0.03836` `[-0.00695, +0.08367]` | `[-0.07297, +0.14969]` | `0.4604` | `94.9%` |
| `S02_POST1993` | Interior | 11 | 4 / 3 / 4 | `+0.00065` `[-0.05238, +0.05369]` | `[-0.08335, +0.08465]` | `0.9865` | `95.8%` |
| `S02_REG_OMIT_2000_04_09` | Full | 12 | 6 / 3 / 3 | `+0.07705` `[+0.01210, +0.14200]` | `[-0.03533, +0.18944]` | `0.1595` | `99.3%` |
| `S02_REG_OMIT_2000_04_09` | Interior | 12 | 5 / 4 / 3 | `+0.01515` `[-0.02531, +0.05560]` | `[-0.05916, +0.08945]` | `0.6624` | `97.4%` |
| `REGULAR_ONLY` (`max/min < 1.3`) | Full | 12 | 7 / 0 / 5 | `+0.02795` `[+0.01383, +0.04207]` | `[+0.00257, +0.05333]` | `0.0338` | `93.0%` |
| `REGULAR_ONLY` (`max/min < 1.3`) | Interior | 12 | 5 / 2 / 5 | `+0.00590` `[-0.00751, +0.01931]` | `[-0.01323, +0.02503]` | `0.5111` | `93.3%` |
| `NON_REGULAR_ONLY` (`max/min >= 1.3`) | Full | 12 | 6 / 3 / 3 | `+0.08600` `[-0.02725, +0.19924]` | `[-0.04118, +0.21317]` | `0.1648` | `99.0%` |
| `NON_REGULAR_ONLY` (`max/min >= 1.3`) | Interior | 12 | 5 / 2 / 5 | `+0.01218` `[-0.05761, +0.08197]` | `[-0.07437, +0.09873]` | `0.7625` | `97.4%` |
| `N_GE_6` (`6 <= n <= 10`) | Full | 12 | 7 / 3 / 2 | `+0.10442` `[+0.00614, +0.20270]` | `[-0.02156, +0.23040]` | `0.0954` | `98.7%` |
| `N_GE_6` (`6 <= n <= 10`) | Interior | 12 | 8 / 3 / 1 | `+0.04318` `[-0.00407, +0.09044]` | `[-0.04617, +0.13253]` | `0.3102` | `96.6%` |
| Grouped `K = 6` (`S02` pooled) | Full | 6 | — | `+0.03022` `[-0.01049, +0.07092]` | `[-0.06024, +0.12067]` | `0.4297` | `89.7%` |
| Grouped `K = 6` (`S02` pooled) | Interior | 6 | — | `+0.00437` `[-0.06948, +0.07822]` | `[-0.09787, +0.10660]` | `0.9168` | `96.9%` |
| Grouped `K = 4` (per catalogue) | Full | 4 | — | `+0.02023` `[-0.00847, +0.04893]` | `[-0.02638, +0.06683]` | `0.2611` | `0.0%` |
| Grouped `K = 4` (per catalogue) | Interior | 4 | — | `+0.03544` `[-0.01398, +0.08486]` | `[-0.04548, +0.11637]` | `0.2577` | `6.7%` |

## Per-Cohort Primary Estimates & `S19A_FOCAL` Validation

| Cohort | Codas (`D`) | `kappa_full` [95% CI] | `p_flip` | Class (Full) | `kappa_int` [95% CI] | `p_flip` | Class (Int) |
| --- | ---: | --- | ---: | --- | --- | ---: | --- |
| `S02_REG` | 7,869 (`50`) | `+0.00198` `[-0.00900, +0.01327]` | `0.7486` | `NULL` | `-0.01123` `[-0.01989, -0.00272]` | `0.0089` | `INVERTED_U` |
| `S02_SH` | 1,592 (`51`) | `+0.18793` `[+0.14370, +0.23410]` | `1.00e-04` | `U_SHAPED` | `+0.09049` `[+0.04938, +0.13353]` | `1.00e-04` | `U_SHAPED` |
| `S02_FP` | 1,621 (`26`) | `+0.33542` `[+0.20659, +0.43948]` | `1.00e-04` | `U_SHAPED` | `+0.25106` `[+0.14525, +0.34750]` | `1.00e-04` | `U_SHAPED` |
| `S02_PALI` | 1,267 (`15`) | `-0.14557` `[-0.24025, -0.06036]` | `0.0065` | `INVERTED_U` | `-0.08559` `[-0.18782, +0.01837]` | `0.1323` | `NULL` |
| `S02_PO` | 1,739 (`15`) | `+0.30519` `[+0.28972, +0.31910]` | `6.10e-05` | `U_SHAPED` | `+0.07863` `[+0.06775, +0.09115]` | `6.10e-05` | `U_SHAPED` |
| `S02_RI` | 963 (`19`) | `+0.28296` `[+0.19442, +0.36620]` | `0.0002` | `U_SHAPED` | `+0.08391` `[+0.03560, +0.13306]` | `0.0022` | `U_SHAPED` |
| `S02_SI` | 460 (`16`) | `-0.20921` `[-0.28209, -0.13254]` | `0.0002` | `INVERTED_U` | `-0.17682` `[-0.23272, -0.12092]` | `3.05e-05` | `INVERTED_U` |
| `S782M_BAL` | 176 (`26`) | `+0.20050` `[+0.12124, +0.27421]` | `0.0002` | `U_SHAPED` | `+0.12037` `[+0.04814, +0.21315]` | `0.0038` | `U_SHAPED` |
| `S782M_HEL` | 980 (`40`) | `-0.05893` `[-0.09786, -0.01837]` | `0.0067` | `INVERTED_U` | `-0.03773` `[-0.07017, -0.00387]` | `0.0308` | `INVERTED_U` |
| `S01_EC1` | 6,033 (`88`) | `-0.00107` `[-0.02084, +0.01809]` | `0.9159` | `NULL` | `-0.14818` `[-0.17170, -0.12518]` | `1.00e-04` | `INVERTED_U` |
| `S01_EC2` | 809 (`6`) | `+0.03016` `[+0.02676, +0.03266]` | `0.0312` | `U_SHAPED` | `+0.00910` `[-0.00355, +0.01715]` | `0.1875` | `NULL` |
| `S03_GAL` | 356 (`23`) | `+0.02010` `[-0.08889, +0.13229]` | `0.7456` | `NULL` | `+0.09882` `[-0.00003, +0.20606]` | `0.0770` | `NULL` |
| `S19A_FOCAL` *(validation, overlaps S01)* | 1,237 (`13`) | `+0.01065` `[-0.01571, +0.03805]` | `0.4626` | `NULL` | `-0.17217` `[-0.22058, -0.12107]` | `0.0005` | `INVERTED_U` |
| `S19A_FOCAL_DROP_BOTH` *(sensitivity)* | 1,186 (`13`) | `+0.01016` `[-0.01687, +0.03670]` | `0.4856` | `NULL` | `-0.17667` `[-0.22440, -0.12064]` | `0.0005` | `INVERTED_U` |

## What to Preserve & Next Decisive Test

- **What to preserve:** Across all 12 non-overlapping cohorts (`23,865` unique codas, `5 <= n <= 10`) plus separate `S19A_FOCAL` (`1,237` codas on `13` dates), within-coda log-ICI quadratic curvature is strongly clan- and type-specific (`I^2 = 99.3%` full, `97.4%` interior), with both significant U-shaped (`6/12` full, `5/12` interior) and inverted-U (`3/12` full, `4/12` interior) cohorts. Excluding the terminal gap eliminates any pooled tendency in both the primary 12-cohort meta-analysis and `REGULAR_ONLY` codas.
- **Next decisive test:** Test within-type and within-individual interior curvature on independent multi-ocean DTAG recordings with verified single-caller attribution and `n >= 6` clicks.

## Verification

- `python3 -I experiments/coda-interval-curvature/score.py --self-test` -> `SELF_TEST PASS`
- `python3 -I experiments/coda-interval-curvature/score.py --data-dir "$D"` -> generates `results.json` and `inputs.sha256`
- `python3 -I experiments/coda-interval-curvature/check.py --data-dir "$D"` -> `CHECK PASS`
- `python3 -I experiments/coda-interval-curvature/render_docs.py --check` -> `RENDER CHECK PASS`
