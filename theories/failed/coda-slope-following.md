# Cross-whale within-coda tempo-slope following (`coda-slope-following`)

- **Status:** `NOT_SUPPORTED` (retired prediction)
- **Owner:** `@hstlx` (with Gemini)
- **Plan commit:** `ccb781cc5245b6fae6376c25d73ee30f1d5b1e63` ([`experiments/coda-slope-following/plan.md`](../../experiments/coda-slope-following/plan.md))
- **Replay & Verification:** [`experiments/coda-slope-following/README.md`](../../experiments/coda-slope-following/README.md) · [`score.py`](../../experiments/coda-slope-following/score.py) · [`check.py`](../../experiments/coda-slope-following/check.py) · [`results.json`](../../experiments/coda-slope-following/results.json) · [`output.txt`](../../experiments/coda-slope-following/output.txt) · [`recount.txt`](../../experiments/coda-slope-following/recount.txt)
- **Closest prior work:** PR `#950` (`cross-whale-rubato`, overall duration), PR `#4949` / `#4979` (closing deceleration vs. latency on `S19A`), PR `#4982` (`coda-dispersion-following`, unsigned `sd(ln ICI)` on `S01`/`S05`).

## One-sentence summary

Although another whale's strictly-prior signed within-coda tempo slope $S(A)$ yields a `+3.461%` leave-one-date-out MSE reduction on `1,053` `S01` Dominica dialogue returns (`6/7` dates positive) and `+2.808%` on `S05`, the apparent gain is explained by shared recording-level repertoire/click-count state rather than causal listening: within-recording shuffles (`p = 0.0880`) and circular rotations (`p = 0.0910`) fail to reach significance, an unheard future cue beats the heard past cue (`+3.874%` vs. `+3.710%`), and restricting to same-click-count returns collapses the gain to `+0.094%`.

## Method and Inputs

We defined the scale-invariant signed log-ICI tempo slope for any coda $c$ with $n \ge 4$ clicks ($m = n - 1 \ge 3$ positive gaps) as $S(c) = \sum_{k=1}^m u_k \ln(\text{ICI}_k) / \sum_{k=1}^m u_k^2$ with $u_k = 2(k-1)/(m-1) - 1 \in [-1, +1]$. Multiplying all ICIs by a constant leaves $S(c)$ identically unchanged (orthogonal to overall duration/rubato), while its sign separates accelerating ($S < 0$) from decelerating ($S > 0$) contours (unlike unsigned dispersion).

- **Inputs (SHA-256 verified):**
  - `S01/sperm-whale-dialogues.csv` (Sharma et al. 2024 / DSWP; SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`): `3,030` rows in the `7` development dates (`7` invalid gaps, `270` cross-tag duplicates dropped, `2,753` kept; `2,707` with $n \ge 4$, `333` lacking prior $P \le 30\text{ s}$, `1,321` lacking strictly-prior other-label cue $A \le 10\text{ s}$, leaving **`1,053` eligible returns**); `810` rows in the `6` later spent `S01` dates (`1` invalid, `80` cross-tag duplicates dropped, `729` kept -> **`265` eligible returns**).
  - `S05/Haifa_annotations.csv` (Gubnitsky et al. / CETI 2023 birth encounter; SHA-256 `a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7`): `5,731` rows (`4` invalid, `5,727` kept -> **`2,242` eligible returns** across `17` recordings; `SegmentWhale` is an overlap-order index per `#159`, not proven caller identity).
- **Models:** Baseline $\hat{y}_0 = \alpha_0 + \beta_0 S(P)$ vs. Full $\hat{y}_1 = \alpha_1 + \beta_1 S(P) + \gamma (S(A) - S(P))$ for $y = S(T) - S(P)$, fitted strictly on training dates (LODO on `S01` dev).

## Results vs. Controls

| Evaluation | Events ($n$) | Groups | $\text{MSE}_{\text{base}}$ | $\text{MSE}_{\text{full}}$ | $\Delta\text{MSE}$ | Rel. Gain | Mean $\gamma$ / Stat |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `S01` dev LODO (primary) | `1,053` | `7` dates (`6/7` pos) | `0.059083` | `0.057038` | `+0.002045` | **`+3.461%`** | $\bar{\gamma} = +0.1617$ |
| `S01` dev without `2015-03-02` | `470` | `6` dates (`5/6` pos) | `0.056577` | `0.054613` | `+0.001964` | `+3.471%` | $\bar{\gamma} = +0.1506$ |
| Within-REC shuffle null (`2,000`) | `1,053` | `7` dates | — | — | mean `+0.001039` | — | **`p = 0.0880`** (FAIL) |
| Within-REC rotation null (`2,000`) | `1,053` | `7` dates | — | — | mean `+0.000962` | — | **`p = 0.0910`** (FAIL) |
| Mirror subset: **heard past** $S(A)$ | `911` | `7` dates | `0.056928` | `0.054816` | `+0.002112` | `+3.710%` | — |
| Mirror subset: **unheard future** $S(A_{\text{next}})$ | `911` | `7` dates | `0.056928` | `0.054723` | **`+0.002205`** | **`+3.874%`** | **Future > Past** (FAIL) |
| Count-controlled LODO ($\ln n_P, \ln n_A$) | `1,053` | `7` dates (`7/7` pos) | `0.060338` | `0.058363` | `+0.001975` | `+3.273%` | $\bar{\gamma} = +0.1792$ |
| **Same-count returns** ($n_T = n_P$) | `843` | `7` dates | `0.017066` | `0.017050` | `+0.000016` | **`+0.094%`** | $\bar{\gamma} = +0.0771$ |
| Frozen transfer: `S01` spent (`6` dates) | `265` | `6` dates (`3/6` pos) | `0.032993` | `0.032990` | `+0.000003` | `+0.010%` | Frozen `S01` dev fit |
| Frozen transfer: `S05` birth (`17` recs) | `2,242` | `17` recs (`14/17` pos) | `0.049567` | `0.048175` | `+0.001392` | `+2.808%` | Overlap-order caveat |

### Per-Date Breakdown (`S01` Development)

| Date | $n$ | $\text{MSE}_{\text{base}}$ | $\text{MSE}_{\text{full}}$ | $\Delta\text{MSE}$ | Rel. Gain | $\gamma_{\text{train}}$ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `2014-04-16` | `57` | `0.115468` | `0.108980` | `+0.006488` | `+5.62%` | `+0.15638` |
| `2014-04-24` | `17` | `0.006977` | `0.003534` | `+0.003442` | `+49.34%` | `+0.16083` |
| `2014-04-29` | `10` | `0.023009` | `0.021915` | `+0.001094` | `+4.75%` | `+0.16293` |
| `2015-03-02` | `583` | `0.061628` | `0.059544` | `+0.002084` | `+3.38%` | `+0.14975` |
| `2015-03-19` | `88` | `0.029239` | `0.029508` | `-0.000268` | `-0.92%` | `+0.16904` |
| `2015-03-26` | `175` | `0.073681` | `0.072739` | `+0.000942` | `+1.28%` | `+0.17958` |
| `2015-03-31` | `123` | `0.031608` | `0.028701` | `+0.002908` | `+9.20%` | `+0.15334` |

### What Could This Study Detect? (`500` Planted-Signal Simulations)

| Planted weight $k$ | Full-gate Power (`pass/500`) | Leave-out-`2015-03-02` Power | Mean Rel. Gain |
| ---: | ---: | ---: | ---: |
| `0.00` (null) | `0.0%` (`0/500`) | `3.2%` | `-0.18%` |
| `0.10` | `49.8%` (`249/500`) | `65.0%` | `+2.17%` |
| `0.20` | **`99.2%`** (`496/500`) | `98.8%` | `+7.05%` |
| `0.30` | **`100.0%`** (`500/500`) | `100.0%` | `+13.14%` |
| `0.40` | **`100.0%`** (`500/500`) | `100.0%` | `+20.26%` |

This rules out causal within-coda tempo-slope following of strength $k \ge 0.20$ on these Dominica dialogues (`99.2%` power, `0.0%` false-alarm rate), while weak following ($k \le 0.10$) remains open.

## Independent Verification

[`check.py`](../../experiments/coda-slope-following/check.py) (100% Python standard library, zero third-party imports) independently re-verified SHA-256 hashes, raw CSV parsing, cross-tag deduplication, slope calculation, LODO OLS via Gaussian elimination, both `2,000`-draw permutation nulls, mirror placebo, count controls, and frozen transfers: **`97/97` checks passed, `max_abs_diff = 1.213e-12` (`ALL CHECKS PASS`)**.

## Limitations & Next Decisive Test

- **Limitations:** All `S01` and `S05` encounters are reused; `S01` `Whale` labels are local to recordings and can pool callers; `S05` `SegmentWhale` is an overlap-order index (`#159`); and recording-level repertoire shifts create a strong non-causal `+1.0%` to `+3.8%` slope correlation even for unheard future codas.
- **Next decisive test:** Test within-type, fixed-click-count tempo-slope following ($n_T = n_P$, same coda type) on **untouched, independently localized multi-whale exchanges** (synchronized dual-tag or multi-hydrophone array recordings with verified caller identity and arrival times) where the listener's own repertoire is held constant and the caller's slope deviates from the local bout mean.

## Ready-to-Append Ledger Rows (Maintainer Reference)

*(Per repository large-file hygiene, `LOG.md`, `SOURCES.md`, `DISCOVERY_REVIEWS.md`, and `experiments/README.md` are not modified directly in this PR; ready-to-append rows are provided below.)*

- **`DISCOVERY_REVIEWS.md`:**
  `| 2026-12-29 | @hstlx | [NEW] Cross-whale within-coda tempo-slope following (`coda-slope-following`) | No discovery changed. Pre-registered LODO test on S01 (1,053 returns, 7 dates) and S05 (2,242 returns) is NOT_SUPPORTED: raw +3.461% gain fails within-REC shuffle (p = 0.0880), circular rotation (p = 0.0910), and unheard future-cue placebo (+3.874% vs. +3.710% heard past), and collapses to +0.094% on same-count returns (n = 843). |`
- **`LOG.md`:**
  `| 2026-12-29 | [NEW] | @hstlx | Cross-whale within-coda tempo-slope following (S01 dev LODO + S01 spent + S05 transfer) | S01 dev LODO +3.461% (6/7 dates) vs. shuffle p = 0.0880, rotation p = 0.0910, unheard future +3.874% > heard past +3.710%, same-count +0.094%; power 99.2% at k = 0.20 | NOT_SUPPORTED | S01, S05 | Test within-type slope following on untouched localized multi-whale exchanges. |`
- **`SOURCES.md` (use log):**
  `| 2026-12-29 | @hstlx | [NEW · Cross-whale within-coda tempo-slope following](theories/failed/coda-slope-following.md) | Reuse [S01](#s01-dominica-dialogues) `sperm-whale-dialogues.csv` (SHA-256 `1856c8bf…`, Sharma et al. 2024 / DSWP) and [S05](#s05-birth-encounter) `Haifa_annotations.csv` (SHA-256 `a5be2fc8…`, Gubnitsky et al. / CETI 2023). No raw rows redistributed; derived aggregate scores only. |`
- **`experiments/README.md`:**
  `[NEW · Cross-whale within-coda tempo-slope following](../theories/failed/coda-slope-following.md) · [Plan](coda-slope-following/plan.md) · [Replay](coda-slope-following/README.md) · [Output](coda-slope-following/output.txt) · [Recount](coda-slope-following/recount.txt). NOT_SUPPORTED: 1,053 S01 dev returns (+3.461% LODO, shuffle p=0.0880, rotation p=0.0910, unheard future +3.874% > heard past +3.710%, same-count +0.094%); 97/97 stdlib checks pass.`
