# T-2927 · Does Sea State Alter Regular Search-Click Pace or Train Duration? (`S299R` Strictly Pre-Exposure Baseline)

- **Verdict:** **`NOT_SUPPORTED`** (frozen decision rule: across `2,241` strictly pre-exposure deduplicated `RC` trains with finite `SeaState` and `Swell` on `12` Norway day-clusters, adding `SeaState` worsened out-of-day LODCO forecasts of `ln(ICI_med)` by `−1.653%`, `3/12` positive clusters, exact `p_cluster = 0.0215`, `p_perm = 0.6786`, 95% CI `[−3.020%, −0.500%]`; `Swell` gave `−2.159%`, `ln(duration)` gave `−0.375%`, and `depth >= 200 m` gave `−1.335%`)
- **Stage & Reuse:** Stage 3 (within-whale acoustic pace vs. environmental sea state; zero listener claim). Reuses the Norway tags / 12 day-clusters of [T-2472](../current/s299r-search-to-buzz.md), [T-2674](s299r-post-buzz-recovery.md), and [PR #2743](https://github.com/DenisSergeevitch/whales2human/pull/2743) (still open).
- **Frozen plan:** [experiments/s299r-sea-state-click-pace/plan.md](../../experiments/s299r-sea-state-click-pace/plan.md) (committed at `78437f20c` before scoring)
- **Code & independent verification:** [score.py](../../experiments/s299r-sea-state-click-pace/score.py) (`--self-test` PASS: noise `−0.434%`, planted `+0.15 * SeaState` gives `+36.260%`, `p_perm = 0.0099`) · [check.py](../../experiments/s299r-sea-state-click-pace/check.py) (pure-Python stdlib Gaussian elimination, 4/4 LODCO evaluations verified, max abs diff `1.066e-14 < 1e-9`)

## 1. Method

Following Isojunno et al. (2021, §3.3), who used `SeaState` as an ambient-noise proxy and reported a tentative `2` to `7 dB` rise in first-click apparent level with sea state, we tested whether `SeaState` (or `Swell`) forecasts regular search-click median pace (`ln ICI_med`) or train duration (`ln duration`) out-of-day on strictly pre-exposure deduplicated `S299R` `RC` trains (`2,241` trains with finite `SeaState` and `Swell` across `12` day-clusters; each tag cut strictly before its first `CAS`/`HPS`/`MPS` sonar row, deduplicated on `(ind, sfromtot)`). We evaluated Leave-One-Day-Cluster-Out (LODCO) ridge regression (`lambda = 1.0`, unpenalized intercept, fold-internal z-scoring `ddof = 1`) beyond `[depth_first, vspeed_mean, pitch_mean, odba_rms, fluken, ln(duration)]`, paired with exact `2^12` day-cluster sign-flip `p_cluster` (on `dMSE`) and a `500`-permutation cluster-mean shuffle null (`p_perm`, seed `20261224`).

## 2. Results (LODCO Ridge, `lambda = 1.0`)

| Analysis | Trains | Clusters | `M0` MSE | `M1` MSE | Equal-Cluster `rel_gain` | Pooled `rel_gain` | Positive Clusters | Mean `beta` | Exact `p_cluster` | Perm `p_perm` | 95% Cluster CI |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| **Primary `P1: ln(ICI_med) ~ SeaState`** | 2,241 | 12 | 0.100627 | 0.101905 | **−1.653%** | −1.406% | 3/12 | +0.0046 | 0.0215 | 0.6786 | `[−3.020%, −0.500%]` |
| Secondary `S1: ln(ICI_med) ~ Swell` | 2,241 | 12 | 0.100627 | 0.102959 | −2.159% | −1.702% | 5/12 | +0.0125 | 0.3682 | 0.8104 | `[−5.241%, +0.169%]` |
| Secondary `S2: ln(dur) ~ SeaState` | 2,241 | 12 | 0.996409 | 1.000603 | −0.375% | −0.494% | 3/12 | −0.0271 | 0.0444 | 0.3832 | `[−0.679%, −0.046%]` |
| Guard `G1`: `depth >= 200 m` (`P1`) | 1,298 | 11 | 0.146700 | 0.150003 | −1.335% | −0.462% | 5/11 | +0.0207 | 0.2129 | 0.6028 | `[−3.145%, +0.147%]` |

## 3. Interpretation

Neither `SeaState` nor `Swell` improved out-of-day forecasts of regular search-click pace (`ln ICI_med`) or train duration (`ln duration`) on strictly pre-exposure `S299R` trains beyond concurrent 3D kinematics; all four evaluations worsened held-out MSE (`−0.38%` to `−2.16%`, `p_perm >= 0.38`).
