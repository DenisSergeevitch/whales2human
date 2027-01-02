# T-5691 · Does a neighbour's horizontal bearing turn predict a sperm whale's next-minute turn beyond own turn and an unheard-future control?

**Verdict: `NOT_SUPPORTED`.** Across `19,569` directed 4-minute simultaneous bearing-turn quads (`345` `(recorder, day)` clusters across `8` Atlantic seafloor sites in `experiments/whale-minutes/`, `T-2986`), Whale A's prior signed bearing turn `dtheta_A(t)` yields a tiny, statistically significant reduction in out-of-fold squared error over Whale B's own prior turn `dtheta_B(t)` (`pooled causal gain = +0.0857%`, cluster mean `delta_causal = +0.0166 deg²`, `p = 0.0002`), **but the unheard-future negative control `dtheta_A(t+2)` achieves an almost identical gain (`+0.0732%`, `p = 0.0001`)** and concurrent `dtheta_A(t+1)` is largest (`+0.1415%`, `p = 0.0073`). The net causal advantage over the unheard future is null (`delta_net = +0.0076 deg²`, `p = 0.8087`), showing that the weak minute-scale turning correlation between nearby (`15°–45°`) whales is **time-symmetric** (shared current, bathymetry, or group drift), not causal acoustic turn-following.

Owner: @kviz781 · PR: [#5691](https://github.com/DenisSergeevitch/whales2human/pull/5691) · Date: 2027-01-02 · Frozen plan: [plan.md](../../experiments/sadeon-causal-vs-future-bearing-turn/plan.md)

## Results (out-of-fold leave-one-cluster-out OLS)

| Slice | Quads | Clusters | Sites | Pooled causal gain | Cluster `delta_causal` (`deg²`) | `p_causal` | Pooled concurrent | Pooled future gain | Cluster `delta_net` (`deg²`) | `p_net` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **P1 (all paced, `angle >= 15°`)** | 19,569 | 345 | 8 | +0.0857% | +0.0166 | 0.0002 | +0.1415% | +0.0732% | +0.0076 | 0.8087 |
| **G1 (confirmed `sperm` days)** | 14,358 | 301 | 8 | +0.0555% | +0.0047 | 0.0184 | +0.1739% | +0.0779% | -0.0007 | 0.7518 |
| **G2 (distinct size `|dpulses| >= 0.5 ms`)** | 2,044 | 168 | 7 | +0.1492% | +0.0012 | 0.7093 | +0.0076% | -0.0824% | +0.0004 | 0.8673 |
| **G3 (wide angle `>= 45°`)** | 8,927 | 230 | 8 | -0.0533% | -0.0058 | 0.0227 | -0.0730% | -0.1107% | -0.0039 | 0.9550 |
| **G4 (leave-one-site-out)** | 19,569 | 8 | 8 | -0.9682% | +0.0109 | 0.1481 | -2.4056% | -1.3910% | +0.0006 | 0.8909 |

- **Handedness invariance:** Because both `A` and `B` are recorded on the same seafloor lander, any recorder-level bearing handedness reversal (`#3158`) negates both `dtheta_A` and `dtheta_B`, leaving their signed covariance and OLS slope unchanged.
- **Data integrity:** `days.csv` SHA-256 `9f1f97a08cf1c7fa…`, 96 `.csv.gz` tables manifest SHA-256 `bac440e42da7cd78…`.
- **Independent verification:** `check.py` (independent 2×2 / 3×3 Cramer's rule solver, zero shared imports) matched `CHECK_PASS max_diff=1.830e-12`.

## Strongest limitation and next decisive test

- **Limitation:** One-minute bearing differences capture slow horizontal drift around a fixed seafloor lander, not rapid (< 30 s) heading turns or discrete acoustic-event responses.
- **Next decisive test:** Test whether discrete male slow-click bout onsets (`experiments/whale-minutes/slow/`) trigger a listener bearing turn or steering shift across all 6 Atlantic sites where slow clicks and simultaneous hunting tracks overlap (extending the open 1-site AEON question in `T-2038` / `T-3626`).

## Replay

```bash
D=$(mktemp -d)
python3 experiments/sadeon-causal-vs-future-bearing-turn/score.py --self-test
python3 experiments/sadeon-causal-vs-future-bearing-turn/score.py --json-out "$D/out.json"
python3 experiments/sadeon-causal-vs-future-bearing-turn/check.py --json-in "$D/out.json"
```
