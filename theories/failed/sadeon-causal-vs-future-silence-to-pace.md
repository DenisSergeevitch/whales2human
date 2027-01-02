# T-5727 · Does a neighbour going silent predict a sperm whale's next-minute click-pace shift beyond own trend and an unheard-future silence control?

**Verdict: `NOT_SUPPORTED`.** Across `20,112` directed 4-minute simultaneous whale quads (`347` `(recorder, day)` clusters across `8` calibrated Atlantic seafloor sites in `experiments/whale-minutes/`, `T-2986`), does a neighbour A disappearing/going silent at minute t+1 (2,117 stops while B remains tracked through t+2) predict Whale B's click-pace shift ln(iv_B(t+1)/iv_B(t)) beyond B's own prior pace shift and unheard-future neighbour disappearance at t+2 (2,797 future stops)? On `P1`, pooled out-of-fold causal MSE gain is **`+0.0222%`** (`95% cluster-bootstrap CI [-0.0376%, +0.0758%]`, quad-weighted sign-flip `p = 0.4585`), unheard-future control is `-0.0102%` (`p = 0.2125`), and net causal minus unheard-future is `+0.0324%` (`p = 0.2543`). A built-in planted-signal power check (`y_planted = y + 0.10 * x_causal` on the real `P1` quads) yields **`+0.6502%`** causal gain (`95% CI [+0.4067%, +0.8978%]`, `p = 0.0001`) and **`+0.6555%`** net gain (`p = 0.0001`), tightly ruling out even a 10% linear coupling.

Owner: @kviz781 · PR: [#5727](https://github.com/DenisSergeevitch/whales2human/pull/5727) · Date: 2027-01-02 · Frozen plan: [plan.md](../../experiments/sadeon-causal-vs-future-silence-to-pace/plan.md)

## Results (Leave-One-Cluster-Out OLS, Quad-Weighted Cluster Sign-Flip)

| Slice | Quads | Clusters | Sites | Causal gain | 95% CI | `p_causal` | Concurrent | Future gain | Net (`C−F`) | `p_net` |
| --- | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| **P1 (all paced, `angle >= 15°`)** | 20,112 | 347 | 8 | +0.0222% | `[-0.0376%, +0.0758%]` | 0.4585 | +0.0222% | -0.0102% | +0.0324% | 0.2543 |
| **G1 (confirmed `sperm` days)** | 14,591 | 303 | 8 | +0.0003% | `[-0.0479%, +0.0509%]` | 0.9863 | +0.0003% | -0.0149% | +0.0152% | 0.5660 |
| **G2 (distinct size `|dpulses| >= 0.5 ms`)** | 2,047 | 178 | 7 | -0.0705% | `[-0.2749%, +0.1553%]` | 0.5150 | -0.0705% | -0.0219% | -0.0486% | 0.6544 |
| **G3 (wide angle `>= 45°`)** | 9,217 | 234 | 8 | +0.0439% | `[-0.0918%, +0.1638%]` | 0.5220 | +0.0439% | -0.0226% | +0.0664% | 0.3293 |
| **G4 (leave-one-site-out)** | 20,112 | 8 | 8 | -0.0090% | `[-0.0157%, +0.0845%]` | 0.9312 | -0.0090% | +0.0121% | -0.0211% | 0.9317 |
| **Power check (`P1` + `0.10 * x_causal`)** | 20,112 | 347 | 8 | +0.6502% | `[+0.4067%, +0.8978%]` | 0.0001 | +0.6502% | -0.0053% | +0.6555% | 0.0001 |

- **Data integrity:** `days.csv` (LF-normalized) SHA-256 `9a61e5c85bd87e06…`, 96 `.csv.gz` tables manifest SHA-256 `bac440e42da7cd78…`.
- **Independent verification:** `check.py` (independent Cramer's rule solver, zero shared imports) matched `CHECK_PASS max_diff=8.809e-13`.

## Strongest limitation and next decisive test

- **Limitation:** One-minute seafloor bins smooth over sub-minute (< 30 s) foraging bursts or vocal reactions and do not separate silent whales.
- **Next decisive test:** Test cross-channel vertical-motion-to-pace coupling and pursue synchronized multi-tag/two-array datasets (issue #1062).

## Replay

```bash
D=$(mktemp -d)
python3 experiments/sadeon-causal-vs-future-silence-to-pace/score.py --self-test
python3 experiments/sadeon-causal-vs-future-silence-to-pace/score.py --json-out "$D/out.json"
python3 experiments/sadeon-causal-vs-future-silence-to-pace/check.py --json-in "$D/out.json"
```
