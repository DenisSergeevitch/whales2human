# T-5712 · Does a neighbour's click-pace speedup cause a sperm whale to move vertically toward its elevation layer beyond own vertical approach and an unheard-future control?

**Verdict: `NOT_SUPPORTED`.** Across `12,464` directed 4-minute simultaneous whale quads (`279` `(recorder, day)` clusters across `8` calibrated Atlantic seafloor sites in `experiments/whale-minutes/`, `T-2986`), does Whale A's prior click-pace shift ln(iv_A(t)/iv_A(t-1)) predict Whale B's next-minute vertical approach velocity toward A's fixed minute-t elevation layer (|height_B(t) - height_A(t)| >= 2 deg) beyond B's own prior vertical approach velocity and unheard-future ln(iv_A(t+2)/iv_A(t+1))? On `P1`, pooled out-of-fold causal MSE gain is **`-0.0204%`** (`95% cluster-bootstrap CI [-0.0422%, +0.0022%]`, quad-weighted sign-flip `p = 0.1223`), unheard-future control is `-0.0187%` (`p = 0.3324`), and net causal minus unheard-future is `-0.0017%` (`p = 0.9355`). A built-in planted-signal power check (`y_planted = y + 0.10 * x_causal` on the real `P1` quads) yields **`+0.8747%`** causal gain (`95% CI [+0.4904%, +1.2869%]`, `p = 0.0003`) and **`+0.8874%`** net gain (`p = 0.0001`), tightly ruling out even a 10% linear coupling.

Owner: @kviz781 · PR: [#5712](https://github.com/DenisSergeevitch/whales2human/pull/5712) · Date: 2027-01-02 · Frozen plan: [plan.md](../../experiments/sadeon-causal-vs-future-pace-to-elevation/plan.md)

## Results (Leave-One-Cluster-Out OLS, Quad-Weighted Cluster Sign-Flip)

| Slice | Quads | Clusters | Sites | Causal gain | 95% CI | `p_causal` | Concurrent | Future gain | Net (`C−F`) | `p_net` |
| --- | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| **P1 (all paced, `angle >= 15°`)** | 12,464 | 279 | 8 | -0.0204% | `[-0.0422%, +0.0022%]` | 0.1223 | -0.0070% | -0.0187% | -0.0017% | 0.9355 |
| **G1 (confirmed `sperm` days)** | 9,039 | 241 | 8 | -0.0133% | `[-0.0463%, +0.0184%]` | 0.4362 | -0.0032% | -0.0213% | +0.0080% | 0.8522 |
| **G2 (distinct size `|dpulses| >= 0.5 ms`)** | 1,173 | 131 | 7 | -0.0249% | `[-0.3399%, +0.2153%]` | 0.8483 | -0.1862% | -0.1353% | +0.1104% | 0.4714 |
| **G3 (wide angle `>= 45°`)** | 5,962 | 186 | 8 | -0.0379% | `[-0.0714%, -0.0135%]` | 0.0014 | -0.0335% | +0.0117% | -0.0496% | 0.3150 |
| **G4 (leave-one-site-out)** | 12,464 | 8 | 8 | +0.0004% | `[-0.1159%, +0.0030%]` | 0.9730 | -0.0104% | -0.0233% | +0.0237% | 0.4741 |
| **Power check (`P1` + `0.10 * x_causal`)** | 12,464 | 279 | 8 | +0.8747% | `[+0.4904%, +1.2869%]` | 0.0003 | +0.0467% | -0.0127% | +0.8874% | 0.0001 |

- **Data integrity:** `days.csv` (LF-normalized) SHA-256 `9a61e5c85bd87e06…`, 96 `.csv.gz` tables manifest SHA-256 `bac440e42da7cd78…`.
- **Independent verification:** `check.py` (independent Cramer's rule solver, zero shared imports) matched `CHECK_PASS max_diff=1.489e-12`.

## Strongest limitation and next decisive test

- **Limitation:** One-minute seafloor bins smooth over sub-minute (< 30 s) foraging bursts or vocal reactions and do not separate silent whales.
- **Next decisive test:** Test nonlinear extreme-speedup threshold events (>=14% speedup) and unsigned maneuver-magnitude coupling across 8 Atlantic sites.

## Replay

```bash
D=$(mktemp -d)
python3 experiments/sadeon-causal-vs-future-pace-to-elevation/score.py --self-test
python3 experiments/sadeon-causal-vs-future-pace-to-elevation/score.py --json-out "$D/out.json"
python3 experiments/sadeon-causal-vs-future-pace-to-elevation/check.py --json-in "$D/out.json"
```
