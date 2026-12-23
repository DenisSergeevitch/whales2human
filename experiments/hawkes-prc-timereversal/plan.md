# Plan · Time-reversal symmetry of Hawkes excitation and bipolar phase-response curves

2026-12-24 · @tot1342 with Antigravity (Gemini) · **exploratory** (outcomes inspected during prior scratch exploration before opening this branch)

## Closest prior results, shared encounters, and decisive observation

Closest prior results: [T-1408 (`joining-summary.md`)](../../theories/current/joining-summary.md), [T-737 (`wearer-join.md`)](../../theories/current/wearer-join.md), and [T-1437 (`near-join.md`)](../../theories/current/near-join.md) established that on Dominica tags (`S01`/`S19A`) whales start codas close together (`0.15–1 s`) more often than expected from `1–3 s`, with a symmetric peak around zero lag, whereas Hawaii towed-array bearing tracks (`S08`, `near-join-calls.csv`) were undetermined (`1.19 [0.63, 2.25]`). We reuse those exact encounters (`S01` 13 dates, `S19A` 14 dates overlapping all 13 `S01` dates, and `S08` 4 encounters). The decisive mathematical observation that separates **directed call-and-response phase resetting** from **time-reversible beat-by-beat co-initiation** is comparing out-of-sample cross-excitation and bipolar Phase-Response Curve (PRC) gains on **forward time ($t$)** versus **full reversed time ($-t$)** — NOT comparing `Own-PAST + Cross-PAST` against `Own-PAST + Cross-FUTURE` on forward time alone, which we show produces a spurious causal arrow whenever callers have a refractory dead-time.

## Status note (exploratory)

All primary point-process, PRC, and survival-conditioned PRC metrics were already explored on these exact reused recordings before this branch was created. Therefore this specification documents the exact reproducible method rather than a blind pre-registration, and **no translation progress bar check is claimed**.

## Data and pinned SHA-256 digests

All external files stay outside the checkout and are verified by SHA-256 before reading:

- **Dominica `S01`** ([SOURCES.md#s01-dominica-dialogues](../../SOURCES.md#s01-dominica-dialogues)): `sperm-whale-dialogues.csv`, SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`. Mapped to calendar dates via `S19A` `Tag -> Date` with Hebrew month normalization (`מרץ -> 03`, `מאי -> 05`). After dropping `nClicks < 3` and applying the T-1560 2 ms deduplication rule (within each date, same `nClicks`, every `ICI_j` within `0.002 s`, and either different tags or same `REC` with `|ΔTsTo| < 0.5 s`), `3,472` calls survive across `13` dates.
- **Dominica `S19A`** ([SOURCES.md#s19a-retagged-deployment](../../SOURCES.md#s19a-retagged-deployment)): `retag.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. After dropping invalid/non-positive ICIs and applying the same T-1560 deduplication + Hebrew month normalization, `3,571` calls survive across `14` dates (overlapping all `13` `S01` dates).
- **Hawaii `S08` derived table** ([SOURCES.md#s08-hawaiian-array](../../SOURCES.md#s08-hawaiian-array), derived in [T-1437](../../theories/current/near-join.md)): `experiments/near-join-calls.csv`, SHA-256 `df9bb3ad9c0a4fda1c6528d88d6a89baadc62f6a77d3046cb6ea66c2b540ac7e`. `1,052` calls across `4` encounters (`2017-07-16`, `2017-07-31`, `2017-09-18`, `2017-10-28`). Bearing tracks are formed by rounding `delay_ms` to the nearest `2.0 ms` (`round(delay_ms / 2.0) * 2.0`).

## Exact mathematical specification

### 1. Synthetic refractory-artifact proof (`10` dates, `5` episodes/date, `30` beats/episode)
- Seed: `np.random.default_rng(20261224)`.
- Shared beat times evolve as `t += max(1.6, Gamma(shape=6.0, scale=0.6))`.
- Each of two callers emits a call at `t + Normal(0, 0.25)` (100% time-symmetric joint distribution).
- Compare:
  - **Invalid naive mirror (forward time only):** `Own-PAST + Cross-PAST` vs. `Own-PAST + Cross-FUTURE` (where `Cross-FUTURE` strictly starts after `t + dt_bin`).
  - **Valid full time-reversal ($t \mapsto -t$):** `Own-PAST + Cross-PAST` on forward time $t$ vs. `Own-PAST + Cross-PAST` on reversed time $t_{\max} + t_{\min} - t$.

### 2. Binned Poisson-GLM Hawkes / PRC / Kuramoto suite (strictly LODO)
- **Unit & eligibility:** Multi-voice episodes (`>= 2` distinct callers) with duration `t_max - t_min >= 15.0 s`; target callers with `>= 3` calls in the episode.
- **Time grid:** `dt_bin = 0.25 s` over `[t_min + 5.0, t_max - 5.0)` (symmetric `5 s` trim at both episode edges so past and future kernels share equal support). Binary target `y_u(t) = 1` if caller `u` has an onset in `[t, t + dt_bin)`.
- **Own-history basis (`M0_own_phase`, 7 features + intercept):**
  - `f_refrac = 1[dt_own < 1.5]` (missing history defaults to `dt_own = 60.0`).
  - `f_cadence = exp(-0.5 * ((ln(clip(dt_own, 0.2, 60.0)) - ln(3.5)) / 0.6)^2)`.
  - `k_own_fast = sum_{0 < t - t_j <= 20} exp(-(t - t_j) / 2.0)`.
  - `k_own_slow = sum_{0 < t - t_j <= 20} exp(-(t - t_j) / 10.0)`.
  - Running oscillator phase from caller's two most recent strictly past calls `(t_0, t_1)`: `period = clip(t_1 - t_0, 1.0, 20.0)`, `active = (has_two and elapsed <= 2 * period)`, `theta = 2 * pi * (elapsed / period)`. Features: `act_b`, `cos_b = active * cos(theta_B)`, `sin_b = active * sin(theta_B)`.
- **Nested cross-whale models:**
  - `M1_hawkes`: `M0 + [cp_fast]`, where `cp_fast = sum_{0 < t - t_j <= 20, other} exp(-(t - t_j) / 0.75)`.
  - `M2_prc`: `M1 + [cp_fast * cos_b, cp_fast * sin_b]`.
  - `M3_kuramoto`: `M1 + [kura_cos, kura_sin]`, where relative phase `theta_B - theta_A` uses the most recently active other caller (smallest `dt_A` among active other callers).
- **Estimation & evaluation:** Penalized Poisson log-likelihood (`eta = clip(X @ w, -12, 5)`, `L2 = 1e-2` on non-intercept weights, `L-BFGS-B`), fit strictly on `date != d_test`, evaluated on `date == d_test` (requiring `>= 5` target events) in **bits per event** (`log_2` likelihood gain divided by number of target events on `d_test`).
- **Naive diagnostic (for comparison only):** On `S01` and `S19A`, also report `M0_simple` (`f_refrac`, `f_cadence`, `k_own_fast`, `k_own_slow`) with `cp_fast` vs. `cf_fast` (`0 < t_j - (t + dt_bin) <= 20`) to quantify the refractory-period asymmetry trap on real data.

### 3. Survival-conditioned PRC (zero length / inspection bias)
- For each caller `u` with `>= 3` calls in a multi-voice episode and consecutive intervals `T_prev = t_k - t_{k-1}` and `T_next = t_{k+1} - t_k`:
  - Require `1.5 <= T_prev <= 15.0 s` and `T_next <= 30.0 s`.
  - At phase landmarks `phi_0 in {0.25, 0.50, 0.75}`, define `t_land = t_k + phi_0 * T_prev`.
  - **Survival condition:** keep only cycles where `t_{k+1} > t_land` (whale `u` has not called yet at `t_land`).
  - **Cue indicator:** `treated = 1` if any other caller starts a call in `[t_k + max(0.05, (phi_0 - 0.15) * T_prev), t_land)`.
  - **Outcome (in cycles):** `rem = (T_next / T_prev) - phi_0`.
  - Score per date: `mean(rem | treated) - mean(rem | control)` across dates with at least one treated and one control cycle.
  - Evaluate in **both** forward time ($t$) and full reversed time ($-t$).

### 4. Uncertainty and hypothesis test
- Equal-date mean across valid dates `D`.
- Exact two-sided `2^D` date sign-flip `p_flip` (deterministic enumeration via `itertools.product((-1, 1), repeat=D)`).
- Leave-one-date-out (`LODO`) min/max range.
- **Directed-causality criterion:** A coupling (`M1`, `M2`, `M3`, or survival PRC) counts as directional only if `Fwd - Rev > 0` with exact `p_flip < 0.05` on both `S01` and `S19A` (and is checked for transfer on `S08`). Otherwise, interpret the coupling as **time-reversible co-initiation / shared rhythm**.

## Independent verification
- `experiments/hawkes-prc-timereversal/check.py` independently re-implements SHA-256 verification, deduplication, date normalization, `M0`/`M1`/`M2` Forward vs. Reversed LODO gains, and survival-conditioned PRC (`phi_0 in {0.25, 0.50, 0.75}`, Forward and Reversed) with zero imports from `run.py`.
