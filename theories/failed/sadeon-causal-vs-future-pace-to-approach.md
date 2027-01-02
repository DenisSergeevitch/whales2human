# T-5698 · Does a neighbour's click-pace speedup cause a sperm whale to steer toward its bearing beyond own approach velocity and an unheard-future control?

**Verdict: `NOT_SUPPORTED`.** Across `17,435` directed 4-minute simultaneous whale quads (`325` `(recorder, day)` clusters across `8` calibrated Atlantic seafloor sites in `experiments/whale-minutes/`, `T-2986`), does Whale A's prior click-pace shift ln(iv_A(t)/iv_A(t-1)) predict Whale B's next-minute angular approach velocity toward A's fixed minute-t bearing beyond B's own prior approach velocity and unheard-future ln(iv_A(t+2)/iv_A(t+1))? On `P1`, pooled out-of-fold causal MSE gain is **`-0.0001%`** (`95% cluster-bootstrap CI [-0.0486%, +0.0542%]`, quad-weighted sign-flip `p = 0.9966`), unheard-future control is `-0.0072%` (`p = 0.0810`), and net causal minus unheard-future is `+0.0071%` (`p = 0.7840`). A built-in planted-signal power check (`y_planted = y + 0.10 * x_causal` on the real `P1` quads) yields **`+1.5175%`** causal gain (`95% CI [+1.0387%, +2.2053%]`, `p = 0.0001`) and **`+1.5255%`** net gain (`p = 0.0001`), tightly ruling out even a 10% linear coupling.

Owner: @kviz781 · PR: [#5698](https://github.com/DenisSergeevitch/whales2human/pull/5698) · Date: 2027-01-02 · Frozen plan: [plan.md](../../experiments/sadeon-causal-vs-future-pace-to-approach/plan.md)

## Results (Leave-One-Cluster-Out OLS, Quad-Weighted Cluster Sign-Flip)

| Slice | Quads | Clusters | Sites | Causal gain | 95% CI | `p_causal` | Concurrent | Future gain | Net (`C−F`) | `p_net` |
| --- | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| **P1 (all paced, `angle >= 15°`)** | 17,435 | 325 | 8 | -0.0001% | `[-0.0486%, +0.0542%]` | 0.9966 | -0.0108% | -0.0072% | +0.0071% | 0.7840 |
| **G1 (confirmed `sperm` days)** | 12,676 | 282 | 8 | +0.0100% | `[-0.0839%, +0.1003%]` | 0.8312 | +0.0253% | -0.0137% | +0.0237% | 0.6199 |
| **G2 (distinct size `|dpulses| >= 0.5 ms`)** | 1,742 | 155 | 7 | +0.0066% | `[-0.3523%, +0.3714%]` | 0.9721 | +0.1098% | -0.0449% | +0.0515% | 0.7755 |
| **G3 (wide angle `>= 45°`)** | 6,793 | 185 | 8 | -0.0332% | `[-0.0585%, -0.0145%]` | 0.0005 | -0.0149% | -0.0142% | -0.0190% | 0.3324 |
| **G4 (leave-one-site-out)** | 17,435 | 8 | 8 | +0.0026% | `[-0.0110%, +0.1960%]` | 0.7684 | -0.0633% | -0.0087% | +0.0113% | 0.3206 |
| **Power check (`P1` + `0.10 * x_causal`)** | 17,435 | 325 | 8 | +1.5175% | `[+1.0387%, +2.2053%]` | 0.0001 | +0.2275% | -0.0081% | +1.5255% | 0.0001 |

- **Data integrity:** `days.csv` (LF-normalized) SHA-256 `9a61e5c85bd87e06…`, 96 `.csv.gz` tables manifest SHA-256 `bac440e42da7cd78…`.
- **Independent verification:** `check.py` (independent Cramer's rule solver, zero shared imports) matched `CHECK_PASS max_diff=6.909e-13`.

## Strongest limitation and next decisive test

- **Limitation:** One-minute seafloor bins smooth over sub-minute (< 30 s) foraging bursts or vocal reactions and do not separate silent whales.
- **Next decisive test:** Test 8-site vertical elevation-angle following, cross-channel click-activity-to-approach steering, and 6-site male slow-click activity/pace shifts.

## Replay

```bash
D=$(mktemp -d)
python3 experiments/sadeon-causal-vs-future-pace-to-approach/score.py --self-test
python3 experiments/sadeon-causal-vs-future-pace-to-approach/score.py --json-out "$D/out.json"
python3 experiments/sadeon-causal-vs-future-pace-to-approach/check.py --json-in "$D/out.json"
```
