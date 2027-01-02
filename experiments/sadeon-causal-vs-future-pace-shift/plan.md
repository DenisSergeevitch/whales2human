# Plan: Does a whale's minute-to-minute click-pace shift predict a neighbor's next-minute pace shift beyond own trend and an unheard-future control?

**Stage:** Stage 4 · Listener (two independently localized simultaneously clicking whales on 4-channel seafloor landers; causal forecast beyond listener's own prior trend and unheard-future negative control).

## Question
When two hunting sperm whales `A` and `B` are simultaneously tracked on a 4-channel seafloor lander (`>= 15°` bearing separation, both passing the canonical `T-2986` `paced` screen) across four consecutive minutes `(t-1, t, t+1, t+2)`, does Whale `A`'s prior minute-to-minute click-pace shift `dA(t) = ln(interval_A(t) / interval_A(t-1))` predict Whale `B`'s next-minute click-pace shift `dB(t+1) = ln(interval_B(t+1) / interval_B(t))` **beyond** Whale `B`'s own prior shift `dB(t)` **and** strictly better than the **unheard-future negative control** `dA(t+2) = ln(interval_A(t+2) / interval_A(t+1))`?

## Closest Prior Results & Distinguishing Observation
- **Closest prior work:** [T-2986](../../tools/whale-minutes.md) (4-channel seafloor whale tables), [shared pace](../../discoveries/shared-pace.md), [alone or in company](../../discoveries/alone-or-in-company.md), [T-4258](../../theories/failed/turn-to-hunter.md) (turning towards a buzz), and [T-2331](https://github.com/DenisSergeevitch/whales2human/pull/2331) (paired depth/pace following on Blake Escarpment).
- **Shared encounters:** Reuses the committed `T-2986` minute-by-minute tables derived from `SADEON` and `S-AEON` (32 deployments across 9 Atlantic sites, Florida to Nova Scotia). Because these recordings have been scored for other questions, this test cannot by itself pass a progress-bar check, but it tests a novel **time-asymmetric causal-vs-future** listener contrast across all 32 deployments simultaneously.
- **Distinguishing observation:**
  - *Own-rhythm / mean reversion* predicts `gain_causal <= 0` once `dB(t)` is in the baseline.
  - *Shared environment / prey patch / common drift* predicts concurrent coupling (`gain_conc`) and time-symmetric lag coupling (`gain_causal <= gain_future`).
  - *Directed causal listening* uniquely predicts BOTH out-of-sample MSE reduction over B's own trend (`gain_causal > 0`, `p < 0.01`) AND a strict causal advantage over the unheard-future control (`gain_net = gain_causal - gain_future > 0`, `p < 0.01`).

## Data, Hygiene & Screening (Frozen Before Scoring)
- **Source:** Committed `T-2986` tables in `experiments/whale-minutes/` (`days.csv` and all 96 `.csv.gz` files across `recordings/`, `whales/`, `minutes/`), derived from [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) and [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings) (University of New Hampshire, JASCO Applied Sciences, NOAA NCEI). Both `score.py` and `check.py` are pure Python 3.11+ standard library; `score.py` records the SHA-256 of `days.csv` and the combined SHA-256 manifest of all 96 `.csv.gz` files.
- **Canonical `T-2986` `paced` screen:** Exclude `kind == 'other'`, `fit < 70`, the 47 Virginia Canyons double-click rows (`VAC2018-510`/`VAC2019-510`, `interval >= 1.4`, `low >= 0.9`), clear `kind = ''` on days where `< 15%` of non-double whales have `pulses`, and require `0.5 <= uneven < 10` and `steady >= 60`.
- **Directed 4-minute quad construction:** Within each recording with `>= 2` paced whales, for every ordered pair `(A, B)` (`A != B`) and minute `t` where `A` has finite positive `interval` & `bearing` at `t-1, t, t+1, t+2`, `B` has finite positive `interval` & `bearing` at `t-1, t, t+1`, and circular bearing separation `ang_diff(bearing_A(t), bearing_B(t)) >= 15°`:
  - `y = ln(interval_B(t+1) / interval_B(t))`
  - `x_self = ln(interval_B(t) / interval_B(t-1))`
  - `x_past = ln(interval_A(t) / interval_A(t-1))` (causal past)
  - `x_conc = ln(interval_A(t+1) / interval_A(t))` (concurrent diagnostic)
  - `x_fut = ln(interval_A(t+2) / interval_A(t+1))` (strictly unheard future negative control)

## Evaluation & Frozen Decision Rule
- **Cross-validation:** Exact leave-one-cluster-out (LOCO) OLS fitting four models per held-out cluster `c`: `M_base` (`y ~ 1 + x_self`), `M_causal` (`y ~ 1 + x_self + x_past`), `M_conc` (`y ~ 1 + x_self + x_conc`), and `M_future` (`y ~ 1 + x_self + x_fut`).
- **Cluster-level paired MSE reductions:** For each cluster `c`, `delta_causal(c) = MSE_base(c) - MSE_causal(c)`, `delta_future(c) = MSE_base(c) - MSE_future(c)`, and `delta_net(c) = delta_causal(c) - delta_future(c)`.
- **Inference:** Two-sided cluster sign-flip permutation test (`N_PERM = 10,000`, deterministic `SplitMix64`) and `5,000`-draw cluster bootstrap 95% CI, weighting each cluster equally.
- **Specifications:**
  - **`P1`:** All paced 4-minute quads (`angle >= 15°`), clustered by `(recorder, day)`.
  - **`G1`:** Confirmed sperm-whale days only (`kind == 'sperm'`), clustered by `(recorder, day)`.
  - **`G2`:** Strictly distinct body sizes (`|pulses_A - pulses_B| >= 0.5 ms`), clustered by `(recorder, day)`.
  - **`G3`:** Wide angular separation (`angle >= 45°`), clustered by `(recorder, day)`.
  - **`G4`:** Leave-one-**site**-out cross-validation across all 8 Atlantic sites.
- **Decision rule:** **`SUPPORTED`** iff `P1` and `G1`–`G4` ALL have `>= 6` clusters, `mean(delta_causal) > 0` (`p < 0.01`), AND `mean(delta_net) > 0` (`p < 0.01`). Otherwise **`NOT_SUPPORTED`**.
