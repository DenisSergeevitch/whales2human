# T-2926 · Post-Buzz Locomotor Effort in Regular Search Trains (`S299R` Strictly Pre-Exposure Baseline)

- **Verdict:** **`NOT_SUPPORTED`** (frozen decision rule: across `3,016` strictly pre-exposure deduplicated baseline `RC` trains on `15` Norway tags / `12` day-clusters, adding `prevLabel == 'BUZZ'` did not improve out-of-day LODCO forecasts of `ln(odba_rms)`: equal-cluster `rel_gain = −0.199%`, `8/12` positive clusters, exact `p_cluster = 0.4648`, circular `p_shift = 0.5170`, 95% CI `[−2.868%, +1.900%]`, and fluking rate `fluken / duration` gave `−0.077%`, `p_cluster = 0.4775`)
- **Stage & Reuse:** Stage 3 (within-whale locomotor recovery after feeding buzzes; zero listener claim). Reuses the 15 Norway tags / 12 day-clusters of [T-2472](../current/s299r-search-to-buzz.md) and [T-2674](s299r-post-buzz-recovery.md) on locomotor effort targets (`ln(odba_rms)`, `fluken / duration`).
- **Frozen plan:** [experiments/s299r-post-buzz-kinematic-effort/plan.md](../../experiments/s299r-post-buzz-kinematic-effort/plan.md) (committed at `c388d5289` before scoring)
- **Code & independent verification:** [score.py](../../experiments/s299r-post-buzz-kinematic-effort/score.py) (`--self-test` PASS: noise cue `−0.159%`, planted `+0.30` gives `+28.200%`, `p_shift = 0.0099`) · [check.py](../../experiments/s299r-post-buzz-kinematic-effort/check.py) (pure-Python stdlib Gaussian elimination, 5/5 LODCO evaluations verified, max abs diff `7.172e-14 < 1e-9`)

*Added 2 January 2027 by @sergey-nechaev ([#5512](https://github.com/DenisSergeevitch/whales2human/pull/5512)):* Without the doubtful trains (at most 5 clicks, or more than 5 a second; the table's authors leave them out) the cue improves the forecast, by 1.0% if they are only marked and by 2.8% if they are left out before the neighbours are looked for, in place of −0.2%. In 20 copies that lack as many trains drawn by lot the gain stays below 0.6% and 2.0%, and in 20 more that keep the doubtful ones below 0.3% and 1.0%. Its interval takes in zero on every copy, so the verdict stays ([T-5512](../../experiments/norway-trains/README.md)).

## 1. Method

On strictly pre-exposure baseline rows of `S299R` (`s299r_supplement.csv`, SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`, cut strictly before each tag's first `CAS`/`HPS`/`MPS` sonar row, deduplicating exact `(ind, sfromtot)` duplicates), we retained `3,016` regular search trains (`608` post-`BUZZ`, `2,408` post-`RC`, `0 <= prev_gap <= 300 s`, `12` day-clusters) and evaluated Leave-One-Day-Cluster-Out (LODCO) ridge regression (`lambda = 1.0`, unpenalized intercept, fold-internal z-scoring `ddof = 1`) predicting `ln(odba_rms)` (`P1`) and `fluken / duration` (`S1`) from `M0 = [depth_first, pitch_first, vspeed_mean, ln(ICI_med), ln(duration), ln(prev_gap + 1)]` vs. `M1 = M0 + [is_post_buzz]`.

## 2. Results (LODCO Ridge, `lambda = 1.0`)

| Target / Analysis | Trains | Clusters | `M0` MSE | `M1` MSE | Equal-Cluster `rel_gain` | Pooled `rel_gain` | Positive Clusters | Mean `beta` | Exact `p_cluster` | Circular `p_shift` | 95% Cluster CI |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| **Primary `P1: ln(odba_rms)`** | 3,016 | 12 | 0.114321 | 0.113612 | **−0.199%** | +1.092% | 8/12 | +0.1116 | 0.4648 | 0.5170 | `[−2.868%, +1.900%]` |
| Secondary `S1: fluken / duration` | 3,016 | 12 | 0.002967 | 0.002968 | −0.077% | +0.010% | 5/12 | +0.0024 | 0.4775 | 0.5549 | `[−0.259%, +0.095%]` |
| Placebo: `nextLabel == 'BUZZ'` on `P1` | 2,947 | 12 | 0.114374 | 0.112680 | +1.639% | +1.896% | 9/12 | +0.1144 | 0.3584 | 0.0020 | `[−2.128%, +4.697%]` |
| Guard `G1`: `prev_gap <= 60 s` on `P1` | 2,954 | 12 | 0.114384 | 0.113914 | −0.179% | +0.827% | 7/12 | +0.0992 | 0.5635 | 0.5090 | `[−2.358%, +1.599%]` |
| Guard `G2`: `depth_first >= 200 m` on `P1` | 2,014 | 12 | 0.169383 | 0.167899 | +0.861% | +0.930% | 8/12 | +0.1241 | 0.2251 | 0.0539 | `[−1.156%, +2.581%]` |

## 3. Interpretation

Adding the preceding buzz label (`prevLabel == 'BUZZ'`) did not improve out-of-day forecasts of train-level locomotor effort (`ln(odba_rms)` or `fluken / duration`) beyond depth, pitch, vertical speed, click pace, train duration, and pause length (`−0.199%`, 95% CI `[−2.868%, +1.900%]`, `p_cluster = 0.4648`, `p_shift = 0.5170`). The strictly-future placebo (`nextLabel == 'BUZZ'`, `+1.639%`, `p_shift = 0.0020`) was larger than the causal post-buzz cue, pointing to foraging-patch state rather than post-buzz locomotor recovery at train-summary scale.
