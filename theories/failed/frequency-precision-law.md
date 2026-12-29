# T-3550 · Usage frequency vs. within-type timing precision across three oceans (`S02`, `S782M`, `S01`): `NULL_OR_MIXED`

- **Status:** Pre-registered reanalysis of familiar coda catalogues ([S02](../../SOURCES.md#s02-pacific-codas), [S782M](../../SOURCES.md#s782m-mediterranean-dialects), [S01](../../SOURCES.md#s01-dominica-dialogues)) — **does not advance the translation progress bar**.
- **Plan & full report:** [plan.md](../../experiments/frequency-precision-law/plan.md) (frozen at `ab3f1f050`) · [report.md](../../experiments/frequency-precision-law/report.md) · [results.json](../../experiments/frequency-precision-law/results.json).
- **Owner:** `@lebedevilya` with Antigravity, corrected with an AI agent · 2026-12-26, corrected 2026-12-27.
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

- **The plan's rule is not met.** The plan asks for `p_sign < 0.05` and adds "at least 9/11 negative". These two do not agree: 9/11 gives `p_sign = 0.0654`, and only 10/11 gives less than 0.05 (`0.0117`). **Read as `p_sign < 0.05`,** both outcomes fail the sign condition: tempo has 9/11 (`0.0654`), rhythm 8/11 (`0.2266`). **Read as 9/11,** tempo passes every condition on `ln_count` and fails only because of `date_prevalence`, which had to be negative with `p_meta < 0.05` and is `+0.0622` (`p_meta = 0.4070`). Rhythm fails under both readings: it has only 8/11, and `date_prevalence` is negative but not below 0.05 (`-0.1165`, `p_meta = 0.1240`). The verdict is `NULL_OR_MIXED` under both readings. (Corrected 2026-12-27.)
- **Positive cohorts:** tempo `S01:EC1`, `S782M:BAL`; rhythm `S02:FP`, `S02:RI`, `S782M:BAL`.
- **The result depends on the covariates.** Without them, `ln_count` and rhythm are negative in 10/11 cohorts (Pearson, sign `p = 0.0117`), and tempo changes sign in three cohorts.
- **Added after scoring.** Without `S02:PO` the tempo mean is `-0.1630` (`p_meta = 0.0520`); rhythm does not depend on one cohort. Without the `S02` months with coarse timing (June 1992 to April 1993) the means are `-0.2650` and `-0.3883`, both negative in 9/11 cohorts. The verdict stays the same.
- **Not 11 independent groups.** 7 of the 11 cohorts share one catalogue and its type definitions, and its clans were named from their codas. So the sign test looks more certain than it is.
- **Clustering circularity caveat:** Even the negative `ln_count` signal cannot distinguish biological motor practice from ICI-clustering geometry (dense high-count canonical clusters vs. broad rare residual bins). See the [full report](../../experiments/frequency-precision-law/report.md) for per-cohort tables, hygiene counts, and replay instructions.
- **Next (corrected 2026-12-27):** we know of no working test without type labels. This page used to advise: "Test cluster-free local k-NN acoustic dispersion in relative-ICI space and individual-caller longitudinal tracks." The first half was wrong. The distance to the nearest calls gets smaller simply because there are more calls. On made-up calls with the same true spread for every type it gave a correlation of -0.85 to -0.76 (10th nearest call), where zero is right. Two measures with regions instead of types failed too. Equal samples inside true types work, but need type borders that do not come from the timing. Single callers are weak: only 8 named whales in `S01` have 10 or more calls of both `1+1+3` and `5R1`. This checks the method only and leaves the verdict as it is. [Table and limits](../../experiments/frequency-precision-law/report.md#correction-of-the-next-step-2026-12-27).
