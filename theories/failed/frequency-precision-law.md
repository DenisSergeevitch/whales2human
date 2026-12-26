# Usage frequency vs. within-type timing precision across three oceans (`S02`, `S782M`, `S01`): `NULL_OR_MIXED`

- **Status:** Pre-registered reanalysis of familiar coda catalogues ([S02](../../SOURCES.md#s02-pacific-codas), [S782M](../../SOURCES.md#s782m-mediterranean-dialects), [S01](../../SOURCES.md#s01-dominica-dialogues)) — **does not advance the translation progress bar**.
- **Plan & full report:** [plan.md](../../experiments/frequency-precision-law/plan.md) (frozen at `ab3f1f050`) · [report.md](../../experiments/frequency-precision-law/report.md) · [results.json](../../experiments/frequency-precision-law/results.json).
- **Owner:** `@lebedevilya` with Antigravity · 2026-12-26.
- **Verdict:** **`NULL_OR_MIXED`** (tempo `tempo_mad`: `NULL_OR_MIXED`; rhythm `rhythm_l2`: `NULL_OR_MIXED`).

## Concise Summary

Across `34,131` kept calls (`38,247` raw rows) and `262` eligible `(coda_type, nclicks)` units (`n >= 15`) in **11/11** cohorts across 3 oceans (7 Pacific clans in `S02`, 2 Mediterranean regions in `S782M`, 2 Caribbean clans in `S01`), equal-sample rarefied timing precision (`k = 10`, `R = 200`, controlling for `nclicks` and `mean_ln_dur`) **failed** the pre-registered criteria for both a universal motor-practice law and a universal phonetic-reduction law:

| Predictor -> Outcome | Cohorts | Mean `r_partial` | Median `r_partial` | Pos / Neg | Sig `p<0.05` (+ / -) | Sign `p` (2-sided) | Meta perm `p` | Pacific | Med. | Carib. |
| --- | ---: | ---: | ---: | :---: | :---: | ---: | ---: | ---: | ---: | ---: |
| **`ln_count` -> `tempo_mad`** (primary) | 11 | `-0.2144` | `-0.1512` | 2 / 9 | 0 / 2 | `0.0654` | `0.0080` | `-0.2761` | `-0.1422` | `-0.0707` |
| **`ln_count` -> `rhythm_l2`** (primary) | 11 | `-0.3458` | `-0.5325` | 3 / 8 | 0 / 5 | `0.2266` | `0.0010` | `-0.3624` | `-0.2134` | `-0.4202` |
| `date_prevalence` -> `tempo_mad` (secondary) | 11 | `+0.0622` | `+0.0136` | 7 / 4 | 1 / 1 | `0.5488` | `0.4070` | `+0.0166` | `+0.1280` | `+0.1562` |
| `date_prevalence` -> `rhythm_l2` (secondary) | 11 | `-0.1165` | `-0.1232` | 5 / 6 | 1 / 3 | `1.0000` | `0.1240` | `-0.1348` | `+0.0035` | `-0.1726` |
| Date-balanced `ln_count` -> `tempo_mad` (`k=5` dates) | 11 | `-0.3239` | `-0.2240` | 2 / 9 | 0 / 3 | `0.0654` | `0.0010` | `-0.3685` | `-0.1453` | `-0.3465` |
| Date-balanced `ln_count` -> `rhythm_l2` (`k=5` dates) | 11 | `-0.3705` | `-0.4482` | 2 / 9 | 0 / 4 | `0.0654` | `0.0010` | `-0.3687` | `-0.1685` | `-0.5785` |

## Why It Failed & Key Caveats

- **Sign consistency failed `< 0.05`:** `ln_count` was negative on average (`-0.2144` tempo, `p_meta = 0.0080`; `-0.3458` rhythm, `p_meta = 0.0010`), but only `9/11` cohorts were negative for tempo (`p_sign = 0.0654`) and `8/11` for rhythm (`p_sign = 0.2266`), with `S01:EC1` and `S782M:BAL` trending positive.
- **Secondary predictor reversed / collapsed:** `date_prevalence` shifted slightly positive for tempo in all 3 oceans (`+0.0622`, `p_meta = 0.4070`) and null for rhythm (`-0.1165`, `p_meta = 0.1240`).
- **Clustering circularity caveat:** Even the negative `ln_count` signal cannot distinguish biological motor practice from ICI-clustering geometry (dense high-count canonical clusters vs. broad rare residual bins). See the [full report](../../experiments/frequency-precision-law/report.md) for per-cohort tables, hygiene counts, and replay instructions.
- **Next:** Test cluster-free local k-NN acoustic dispersion in relative-ICI space and individual-caller longitudinal tracks.
