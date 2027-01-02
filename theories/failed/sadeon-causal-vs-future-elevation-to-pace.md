# T-5728 · Does a neighbour's vertical elevation-angle shift predict a sperm whale's next-minute click pace beyond own pace shift and an unheard-future control?

**Verdict: `NOT_SUPPORTED`.** Across `17,869` directed 4-minute simultaneous whale quads (`332` `(recorder, day)` clusters across `8` calibrated Atlantic seafloor sites in `experiments/whale-minutes/`, `T-2986`), does Whale A's prior vertical elevation-angle shift dh_A(t) = height_A(t) - height_A(t-1) predict Whale B's next-minute click-pace shift ln(iv_B(t+1)/iv_B(t)) beyond B's own prior pace shift and unheard-future dh_A(t+2)? On `P1`, pooled out-of-fold causal MSE gain is **`-0.0062%`** (`95% cluster-bootstrap CI [-0.0364%, +0.0181%]`, quad-weighted sign-flip `p = 0.6493`), unheard-future control is `-0.0098%` (`p = 0.2244`), and net causal minus unheard-future is `+0.0036%` (`p = 0.8063`). A built-in planted-signal power check (`y_planted = y + 0.10 * x_causal` on the real `P1` quads) yields **`+0.9347%`** causal gain (`95% CI [+0.5923%, +1.3239%]`, `p = 0.0001`) and **`+0.9311%`** net gain (`p = 0.0002`), tightly ruling out even a 10% linear coupling.

Owner: @kviz781 · PR: [#5728](https://github.com/DenisSergeevitch/whales2human/pull/5728) · Date: 2027-01-02 · Frozen plan: [plan.md](../../experiments/sadeon-causal-vs-future-elevation-to-pace/plan.md)

## Results (Leave-One-Cluster-Out OLS, Quad-Weighted Cluster Sign-Flip)

| Slice | Quads | Clusters | Sites | Causal gain | 95% CI | `p_causal` | Concurrent | Future gain | Net (`C−F`) | `p_net` |
| --- | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| **P1 (all paced, `angle >= 15°`)** | 17,869 | 332 | 8 | -0.0062% | `[-0.0364%, +0.0181%]` | 0.6493 | -0.0102% | -0.0098% | +0.0036% | 0.8063 |
| **G1 (confirmed `sperm` days)** | 13,012 | 290 | 8 | -0.0130% | `[-0.0273%, -0.0000%]` | 0.0587 | -0.0132% | -0.0185% | +0.0055% | 0.5981 |
| **G2 (distinct size `|dpulses| >= 0.5 ms`)** | 1,812 | 165 | 7 | -0.0907% | `[-0.2309%, +0.0081%]` | 0.1169 | -0.0201% | +0.2127% | -0.3034% | 0.1487 |
| **G3 (wide angle `>= 45°`)** | 8,118 | 216 | 8 | -0.0222% | `[-0.0808%, +0.0213%]` | 0.3932 | -0.0161% | -0.0308% | +0.0086% | 0.7625 |
| **G4 (leave-one-site-out)** | 17,869 | 8 | 8 | -0.0639% | `[-0.0806%, +0.0203%]` | 0.5089 | -0.2454% | -0.4257% | +0.3618% | 0.5410 |
| **Power check (`P1` + `0.10 * x_causal`)** | 17,869 | 332 | 8 | +0.9347% | `[+0.5923%, +1.3239%]` | 0.0001 | -0.0091% | +0.0036% | +0.9311% | 0.0002 |

- **Data integrity:** `days.csv` (LF-normalized) SHA-256 `9a61e5c85bd87e06…`, 96 `.csv.gz` tables manifest SHA-256 `bac440e42da7cd78…`.
- **Independent verification:** `check.py` (independent Cramer's rule solver, zero shared imports) matched `CHECK_PASS max_diff=2.500e-13`.

## Strongest limitation and next decisive test

- **Limitation:** One-minute seafloor bins smooth over sub-minute (< 30 s) foraging bursts or vocal reactions and do not separate silent whales.
- **Next decisive test:** Acquire synchronized multi-tag (depth + magnetometer heading + audio) or two-array 3D datasets (issue #1062) to test sub-minute listener responses.

## Replay

```bash
D=$(mktemp -d)
python3 experiments/sadeon-causal-vs-future-elevation-to-pace/score.py --self-test
python3 experiments/sadeon-causal-vs-future-elevation-to-pace/score.py --json-out "$D/out.json"
python3 experiments/sadeon-causal-vs-future-elevation-to-pace/check.py --json-in "$D/out.json"
```
