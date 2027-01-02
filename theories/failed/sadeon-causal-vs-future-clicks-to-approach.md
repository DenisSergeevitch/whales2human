# T-5704 · Does a neighbour's click-activity surge or drop cause a sperm whale to steer toward its bearing beyond own approach velocity and an unheard-future control?

**Verdict: `NOT_SUPPORTED`.** Across `19,108` directed 4-minute simultaneous whale quads (`340` `(recorder, day)` clusters across `8` calibrated Atlantic seafloor sites in `experiments/whale-minutes/`, `T-2986`), does Whale A's prior log click-activity shift ln((clicks_A(t)+1)/(clicks_A(t-1)+1)) predict Whale B's next-minute angular approach velocity toward A's fixed minute-t bearing beyond B's own prior approach velocity and unheard-future dC_A(t+2)? On `P1`, pooled out-of-fold causal MSE gain is **`-0.0033%`** (`95% cluster-bootstrap CI [-0.0236%, +0.0131%]`, quad-weighted sign-flip `p = 0.7185`), unheard-future control is `-0.0142%` (`p = 0.0001`), and net causal minus unheard-future is `+0.0110%` (`p = 0.2512`). A built-in planted-signal power check (`y_planted = y + 0.10 * x_causal` on the real `P1` quads) yields **`+1.0466%`** causal gain (`95% CI [+0.6964%, +1.5996%]`, `p = 0.0001`) and **`+1.0632%`** net gain (`p = 0.0001`), tightly ruling out even a 10% linear coupling.

Owner: @kviz781 · PR: [#5704](https://github.com/DenisSergeevitch/whales2human/pull/5704) · Date: 2027-01-02 · Frozen plan: [plan.md](../../experiments/sadeon-causal-vs-future-clicks-to-approach/plan.md)

## Results (Leave-One-Cluster-Out OLS, Quad-Weighted Cluster Sign-Flip)

| Slice | Quads | Clusters | Sites | Causal gain | 95% CI | `p_causal` | Concurrent | Future gain | Net (`C−F`) | `p_net` |
| --- | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| **P1 (all paced, `angle >= 15°`)** | 19,108 | 340 | 8 | -0.0033% | `[-0.0236%, +0.0131%]` | 0.7185 | -0.0096% | -0.0142% | +0.0110% | 0.2512 |
| **G1 (confirmed `sperm` days)** | 14,011 | 296 | 8 | -0.0067% | `[-0.0248%, +0.0088%]` | 0.4143 | -0.0138% | -0.0180% | +0.0113% | 0.4891 |
| **G2 (distinct size `|dpulses| >= 0.5 ms`)** | 1,959 | 162 | 7 | -0.0980% | `[-0.2935%, +0.0758%]` | 0.2836 | -0.0826% | -0.1029% | +0.0049% | 0.9603 |
| **G3 (wide angle `>= 45°`)** | 7,400 | 197 | 8 | -0.0191% | `[-0.0972%, +0.0356%]` | 0.5629 | -0.0219% | -0.0175% | -0.0016% | 0.9610 |
| **G4 (leave-one-site-out)** | 19,108 | 8 | 8 | -0.0005% | `[-0.0018%, +0.0506%]` | 0.9545 | -0.0022% | -0.0115% | +0.0110% | 0.0372 |
| **Power check (`P1` + `0.10 * x_causal`)** | 19,108 | 340 | 8 | +1.0466% | `[+0.6964%, +1.5996%]` | 0.0001 | +0.0854% | -0.0166% | +1.0632% | 0.0001 |

- **Data integrity:** `days.csv` (LF-normalized) SHA-256 `9a61e5c85bd87e06…`, 96 `.csv.gz` tables manifest SHA-256 `bac440e42da7cd78…`.
- **Independent verification:** `check.py` (independent Cramer's rule solver, zero shared imports) matched `CHECK_PASS max_diff=1.033e-12`.

## Strongest limitation and next decisive test

- **Limitation:** One-minute seafloor bins smooth over sub-minute (< 30 s) foraging bursts or vocal reactions and do not separate silent whales.
- **Next decisive test:** Test 6-site male slow-click bout onsets on listener click activity and click pace (extending T-2038 beyond AEON).

## Replay

```bash
D=$(mktemp -d)
python3 experiments/sadeon-causal-vs-future-clicks-to-approach/score.py --self-test
python3 experiments/sadeon-causal-vs-future-clicks-to-approach/score.py --json-out "$D/out.json"
python3 experiments/sadeon-causal-vs-future-clicks-to-approach/check.py --json-in "$D/out.json"
```
