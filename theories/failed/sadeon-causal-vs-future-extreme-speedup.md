# T-5714 · Do abrupt neighbour click-pace speedups (>=14%) trigger next-minute approach steering beyond own approach velocity and an unheard-future control?

**Verdict: `NOT_SUPPORTED`.** Across `17,435` directed 4-minute simultaneous whale quads (`325` `(recorder, day)` clusters across `8` calibrated Atlantic seafloor sites in `experiments/whale-minutes/`, `T-2986`), does a binary abrupt click-pace speedup indicator by Whale A (ln(iv_A(t)/iv_A(t-1)) <= -0.15, >=14% faster clicking; 2,615 events) predict Whale B's next-minute angular approach velocity toward A's fixed minute-t bearing beyond B's own prior approach velocity and unheard-future extreme speedups? On `P1`, pooled out-of-fold causal MSE gain is **`-0.0148%`** (`95% cluster-bootstrap CI [-0.0348%, +0.0010%]`, quad-weighted sign-flip `p = 0.0900`), unheard-future control is `-0.0110%` (`p = 0.0002`), and net causal minus unheard-future is `-0.0037%` (`p = 0.6466`). A built-in planted-signal power check (`y_planted = y + 0.10 * x_causal` on the real `P1` quads) yields **`+2.2703%`** causal gain (`95% CI [+1.6787%, +3.0418%]`, `p = 0.0001`) and **`+2.2768%`** net gain (`p = 0.0001`), tightly ruling out even a 10% linear coupling.

Owner: @kviz781 · PR: [#5714](https://github.com/DenisSergeevitch/whales2human/pull/5714) · Date: 2027-01-02 · Frozen plan: [plan.md](../../experiments/sadeon-causal-vs-future-extreme-speedup/plan.md)

## Results (Leave-One-Cluster-Out OLS, Quad-Weighted Cluster Sign-Flip)

| Slice | Quads | Clusters | Sites | Causal gain | 95% CI | `p_causal` | Concurrent | Future gain | Net (`C−F`) | `p_net` |
| --- | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| **P1 (all paced, `angle >= 15°`)** | 17,435 | 325 | 8 | -0.0148% | `[-0.0348%, +0.0010%]` | 0.0900 | -0.0114% | -0.0110% | -0.0037% | 0.6466 |
| **G1 (confirmed `sperm` days)** | 12,676 | 282 | 8 | -0.0287% | `[-0.0561%, -0.0021%]` | 0.0498 | +0.0029% | -0.0180% | -0.0107% | 0.4627 |
| **G2 (distinct size `|dpulses| >= 0.5 ms`)** | 1,742 | 155 | 7 | -0.1470% | `[-0.2841%, -0.0050%]` | 0.0612 | -0.0456% | -0.0505% | -0.0965% | 0.3653 |
| **G3 (wide angle `>= 45°`)** | 6,793 | 185 | 8 | -0.0212% | `[-0.0624%, +0.0092%]` | 0.1889 | +0.0065% | -0.0337% | +0.0125% | 0.5338 |
| **G4 (leave-one-site-out)** | 17,435 | 8 | 8 | +0.0022% | `[-0.0255%, +0.0368%]` | 0.3255 | -0.0399% | -0.0032% | +0.0055% | 0.3195 |
| **Power check (`P1` + `0.10 * x_causal`)** | 17,435 | 325 | 8 | +2.2703% | `[+1.6787%, +3.0418%]` | 0.0001 | +0.0129% | -0.0065% | +2.2768% | 0.0001 |

- **Data integrity:** `days.csv` (LF-normalized) SHA-256 `9a61e5c85bd87e06…`, 96 `.csv.gz` tables manifest SHA-256 `bac440e42da7cd78…`.
- **Independent verification:** `check.py` (independent Cramer's rule solver, zero shared imports) matched `CHECK_PASS max_diff=1.907e-12`.

## Strongest limitation and next decisive test

- **Limitation:** One-minute seafloor bins smooth over sub-minute (< 30 s) foraging bursts or vocal reactions and do not separate silent whales.
- **Next decisive test:** Test unsigned maneuver-magnitude coupling (|dtheta_A(t)| -> |dtheta_B(t+1)|) across 8 Atlantic sites and pursue synchronized multi-tag/two-array datasets (issue #1062).

## Replay

```bash
D=$(mktemp -d)
python3 experiments/sadeon-causal-vs-future-extreme-speedup/score.py --self-test
python3 experiments/sadeon-causal-vs-future-extreme-speedup/score.py --json-out "$D/out.json"
python3 experiments/sadeon-causal-vs-future-extreme-speedup/check.py --json-in "$D/out.json"
```
