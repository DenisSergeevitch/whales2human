# Pre-registered Plan: Does another whale's within-coda rhythmic dispersion predict the listener's next-coda rhythmic dispersion?

- **Date frozen:** 2026-12-29 (before any outcome was computed)
- **Owner:** `@hstlx` (autonomous analysis with Gemini)
- **Status:** Exploratory on reused `S01` development dates; independent transfer check on `S05` (2023 birth encounter)
- **Target track:** `[NEW]` (parent: recipient goal in `AGENTS.md` and `T02` shared rhythm / `theories/current/coda-choice-summary.md`)

## 1. Scientific question and competing explanations

When one sperm whale (caller $A$) finishes a coda with a particular level of **within-coda rhythmic dispersion** — how unequal its internal inter-click intervals (ICIs) are, independent of overall tempo — does a listening whale ($B$) shift the rhythmic dispersion of its next coda toward $A$'s dispersion, beyond $B$'s own prior dispersion, click count, and local bout activity?

Define scale-invariant within-coda rhythmic dispersion for any coda $c$ with $n \ge 4$ clicks ($m = n - 1 \ge 3$ strictly positive, finite intervals $\text{ICI}_1, \dots, \text{ICI}_m$) as the population standard deviation of its log inter-click intervals:

$$V(c) = \sqrt{\frac{1}{m}\sum_{k=1}^{m}\left(\ln \text{ICI}_k - \overline{\ln \text{ICI}}\right)^2}$$

- $V(c) = 0$ for a perfectly isochronous (regular) coda and increases with internal rhythmic contrast (e.g., `1+1+3` vs `5R1`).
- $V(c)$ is invariant to uniform tempo scaling (rubato: $\text{ICI}_k \mapsto \alpha\,\text{ICI}_k$ leaves $V(c)$ unchanged), separating internal rhythmic contrast from overall coda duration and inter-coda calling pace.

Two explanations predict different outcomes:

1. **Rhythmic-dispersion convergence (listener response):** Hearing $A$'s coda $H$ pulls $B$'s next coda dispersion $V(T)$ toward $V(H)$ beyond $B$'s own prior dispersion $V(P)$, click counts, and recent bout activity. Adding $z = V(H) - V(P)$ reduces leave-one-date-out (LODO) squared error with a positive coefficient $\beta_z > 0$, beats within-recording shuffles and cyclic rotations, transfers to `S05`, and beats an unheard future coda $V(F)$ from the same caller role after $T$ ends.
2. **Own habit and shared bout state (null / rival):** Any apparent similarity between $V(H)$ and $V(T)$ is explained by $B$'s own prior dispersion $V(P)$, click-count composition, or shared bout-level state. Adding $z$ fails to improve out-of-sample forecasts, fails within-recording permutation/rotation nulls, or performs no better than the unheard future mirror $V(F)$.

**Closest prior results and what distinguishes this test:** `T-34` (`theories/failed/rubato-following.md`) tested **total coda duration** ($\ln \text{dur}$) on the same `S01` development dates and found unheard future codas matched better than heard codas ($D = -0.124$); `T-214` (`theories/failed/pace-following.md`) tested **inter-coda period** ($\ln Q \to \ln T$) on `S01` and `S05` and failed; `T-2434` (`theories/current/coda-contour-contagion.md`) tested **signed linear log-ICI slope** on `S19A` and found coda type absorbed the gain; `T-263` (`theories/failed/regular-invites.md`) tested whether cue regularity predicts **reply probability** within 2 s and failed. None tested whether scale-invariant **within-coda rhythmic dispersion** $V(c)$ transfers from caller to listener across turns on `S01` and independently on `S05`, with click-count controls and a matched unheard-future mirror.

**Progress-bar note:** Because `S01` development dates are reused across earlier studies, a positive result here could at most establish an exploratory `found` pattern on `S01` with a single-encounter transfer check on `S05` (not `held` or `transferred` across multiple untouched encounters).

## 2. Data sources, versions, and splits

1. **Primary (Development) — `S01` (`sperm-whale-dialogues.csv`):**
   - Stewards: Sharma et al. (2024) / Project CETI / Dominica Sperm Whale Project (DSWP).
   - Required SHA-256: `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`.
   - Columns used: `REC`, `Whale`, `TsTo`, `nClicks`, `ICI1..ICI{nClicks-1}`.
   - Coverage unit: `REC`. Nothing crosses `REC` boundaries.
   - Development split: the 7 standard `S01` development dates, one tag per date (same selection as `experiments/pace_following.py` and `overlap.py`; later 6 spent dates are excluded and counted):
     - `106a` (`2014-04-16`), `114b` (`2014-04-24`), `119b` (`2014-04-29`), `061b` (`2015-03-02`), `078a` (`2015-03-19`), `085a` (`2015-03-26`), `090b` (`2015-03-31`), where tag is `REC[2:6]`.
   - Cross-tag duplicate screen (applied before selecting the 7 tags, identical to `pace_following.py`): compare every `Whale == "1"` coda across distinct tags of the same day (`tag[:3]`). Any pair with equal `nClicks` and `|ICI_k_a - ICI_k_b| <= 0.002` s for all $k = 1, \dots, n - 1$ is flagged on **both** tags.
2. **Independent Transfer — `S05` (`Haifa_annotations.csv`):**
   - Stewards: Aluma et al. (2023 Dominica birth encounter; distinct year, team, and animals; 17 `Recording` units).
   - Required SHA-256: `a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7`.
   - Columns used: `Recording`, `SegmentWhale`, `TfS`, `ICI1..ICI40` (trailing empty/NaN/zero ICIs dropped; `nClicks = len(icis) + 1`).
   - Coverage unit: `Recording`. Scored once with the model frozen on all 7 `S01` development dates. Reporting units: recordings with $\ge 10$ eligible events, averaged equally.

## 3. Event construction, prediction time, and eligibility

Within each coverage unit (`REC` in `S01`, `Recording` in `S05`):
- Start time $s(c) = \text{TsTo}$ (`S01`) or $\text{TfS}$ (`S05`).
- End time $e(c) = s(c) + \sum_{k=1}^{m} \text{ICI}_k$.
- Sort codas by `(s(c), file_line_number)`.
- Recipient $B$: in `S01`, `Whale == "1"` (presumed tag wearer; local annotation label only); in `S05`, every `SegmentWhale` role in turn.
- **Prediction time:** $\tau = s(T)$ (strictly causal: all predictors use only codas with $e(c) \le s(T)$).

Each candidate target coda $T$ of role $B$ is retained or excluded with **exactly one** reason, checked in this order:
1. `short_or_invalid_T`: $T$ has $n < 4$ clicks ($m < 3$) or any non-finite or $\le 0$ ICI.
2. `no_prev_B`: no earlier valid coda $P$ ($n \ge 4$, all ICIs finite $> 0$) of the same role $B$ in the same unit with $e(P) \le s(T)$ and $s(T) - s(P) \le 60.0$ s. (Select the latest such $P$ by $s(P)$, tie-breaking by higher line number.)
3. `no_heard_cue`: no valid coda $H$ ($n \ge 4$, all ICIs finite $> 0$) of another role ($\text{role}(H) \ne B$) in the same unit with $s(H) > s(P)$ and $s(T) - 10.0\text{ s} \le e(H) \le s(T)$. (Select the latest-ending such $H$, tie-breaking by later start then lower line number.)
4. `duplicate` (`S01` only): $P$, $H$, or $T$ is a cross-tag flagged duplicate row.

Missing annotations are never coded as silence or zero dispersion; events without a qualifying $P$ or $H$ abstain and are counted in the reconciled exclusion table.

## 4. Model, metric, and decision rule

- **Outcome:** $y = V(T) - V(P)$.
- **Baseline (`M0`) features:**
  1. $V(P)$ (prior dispersion; controls for regression to the mean)
  2. $\ln(\text{dur}(P))$ where $\text{dur}(P) = \sum \text{ICI}_P$
  3. $\ln(\max(s(T) - s(P), 10^{-6}))$ (elapsed time since $P$ started)
  4. $\ln(1 + n_{\text{other}})$, where $n_{\text{other}}$ is the count of all other-role codas (any click count) ending in $(s(T) - 10.0, s(T)]$
  5. $n_{\text{clicks}}(P)$ and $n_{\text{clicks}}(H)$ (controls for click-count shifts)
- **Update (`M1`) feature:** adds $z = V(H) - V(P)$.
- **Estimator:** Ridge regression ($\lambda = 1.0$) on predictors standardized using training-fold means and population SDs only (SD = 0 replaced by 1.0), with an unpenalized intercept.
- **Validation & primary score:** Leave-one-date-out (LODO) across the 7 `S01` development dates. For each held-out date $d$, $\text{Gain}(d) = \text{MSE}_0(d) - \text{MSE}_1(d)$. Primary score = equal-date mean gain $\overline{\Delta\text{MSE}} = \frac{1}{7}\sum_d \text{Gain}(d)$.

**Frozen decision rule:**
- **`SUPPORTED`** requires ALL five:
  - **(a)** $\overline{\Delta\text{MSE}} > 0$ AND strictly above the 95th percentile ($p < 0.05$) of both **1,000 within-`REC` shuffles** of $z$ and **1,000 within-`REC` cyclic rotations** of $z$ (`seed = 20261229`, refitting every LODO fold);
  - **(b)** $\text{Gain}(d) > 0$ on at least **5 of 7** development dates;
  - **(c)** fitted $\beta_z > 0$ in at least **5 of 7** LODO folds;
  - **(d)** dropping the dominant date (largest event count, expected `2015-03-02`) from both training and testing and refitting 6-date LODO still gives $\overline{\Delta\text{MSE}} > 0$;
  - **(e)** on the matched **time-mirror placebo** subset (events where $H$'s role also produces an unheard valid coda $F$ with $e(T) < s(F) \le e(T) + 10.0$ s in the same `REC`, unflagged in `S01`), the equal-date gain of heard $z_{\text{past}} = V(H) - V(P)$ exceeds that of unheard $z_{\text{future}} = V(F) - V(P)$.
- **`NOT_SUPPORTED`** if (a) or (b) fails, or if (e) fails ($z_{\text{future}} \ge z_{\text{past}}$).
- **`INCONCLUSIVE`** if (a), (b), and (e) pass, but (c) or (d) fails, or if `S01` passes all five and the `S05` recording-averaged transfer gain is $\le 0$.

## 5. Controls, sensitivities, and what this study could detect

- **What could this study detect?** Before interpreting any null result, we run a synthetic **planted-effect power check** (`seed = 20261229`) injecting fractional convergence $y' = y + k\,(V(H) - V(P))$ for $k \in \{0.10, 0.20, 0.25, 0.35\}$ (and also on the 6-date sample without the dominant date) through the full LODO + 1,000-shuffle decision rule to establish the minimum detectable convergence fraction $k$. Because `S01` has only 7 development dates with one dominant date (`2015-03-02`), weak convergence ($k \le 0.10$) or rare-context convergence may remain below the detection threshold; any null verdict is strictly bounded by the planted-effect threshold and the 95% uncertainty interval.
- **Same-click-count sensitivity:** Restrict to events where $n(P) = n(H) = n(T)$, and separately to 5-click codas ($n(P) = n(H) = n(T) = 5$), removing all click-count differences.
- **Leave-one-date-out sensitivity:** Drop each of the 7 dates in turn from training and testing and report the 6-date LODO gain.
- **Independent verification:** A standalone stdlib-only `check.py` (zero shared code with `score.py`) recomputes SHA-256 digests, exclusion counts, LODO MSEs, coefficients, time-mirror placebo, and `S05` transfer from scratch and asserts `max_abs_diff < 1e-12`.

## 6. Known limitations and competing explanations

- Local role numbers (`Whale`, `SegmentWhale`) are tag/recording-local annotations; role 1 is presumed, not acoustically verified, to be the tag wearer, and other roles may pool multiple whales.
- A tag recording $H$ does not prove the wearer heard $H$; travel time is ignored beyond $e(H) \le s(T)$.
- Shared bout-level coda repertoire or social context can induce symmetric correlation between $V(H)$ and $V(T)$; the time-mirror placebo ($F$ after $T$) directly probes this confound.
- `S01` development dates are reused across prior studies; `S05` is a single 2023 encounter (17 recordings).
