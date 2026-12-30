# T-4772 · Second vs. first interval ratio ln(ICI2 / ICI1) in 4-click Pacific codas (S02)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Pacific coda catalogue; zero listener or next-move claim) · **Frozen plan commit:** `c83d1c72ad` · **PR:** [#4772](https://github.com/DenisSergeevitch/whales2human/pull/4772)

## Question
In 4-click named-clan Pacific codas (`nclicks == 4`, `len(icis) == 3`) in `S02`, is `ln(ICI2 / ICI1)` systematically nonzero across recording dates and locations?

## Results
| Spec | Units | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive units |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 120 | 3244 | 0.2207 | [0.1657, 0.2784] | 0.0001 | 96/120 |
| `G1` | 56 | 2472 | 0.2244 | [0.1349, 0.3141] | 0.0001 | 44/56 |
| `G2` | 20 | 3239 | 0.1831 | [0.0725, 0.2881] | 0.0054 | 16/20 |
| `G3` | 10 | 118 | 0.0421 | [0.0055, 0.0805] | 0.0614 | 7/10 |
| `G4` | 34 | 811 | 0.0414 | [-0.0466, 0.1292] | 0.3634 | 21/34 |

## Interpretation & Scope
- `S02` (`pacific_coda_data.csv`, SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`) is filtered to all 7 named Pacific clans (`REG`, `SH`, `FP`, `PALI`, `PO`, `RI`, `SI`), complete dates (`len(date) >= 8`), and rows with `nclicks == len(icis) + 1` across `ICI1`–`ICI30`.
- `G2` computes each `(loc, date)` score separately (`>= 6` codas) before averaging across dates within each location.
- No discovery or translation check changed. This is a within-coda structural measurement on a reused catalogue with no caller-identity or listener-response claim.

## Strongest Limitation & Next Decisive Test
- Reused `S02` codas lack individual whale identity and synchronous recipient behavioral tracks, so catalogue-level structure cannot separate individual vocal habits from social signaling.
- Next decisive test: measure the same interval structure on newly collected, individually attributed multi-tag recordings with pre-call listener baselines.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=5.551e-17).
```bash
D=$(mktemp -d)
python3 experiments/s02-4click-ici2-vs-ici1-ratio/score.py --self-test
python3 experiments/s02-4click-ici2-vs-ici1-ratio/score.py --data-dir "$DATA_DIR" --json-out "$D/s02-4click-ici2-vs-ici1-ratio.json"
python3 experiments/s02-4click-ici2-vs-ici1-ratio/check.py --data-dir "$DATA_DIR" --json-in "$D/s02-4click-ici2-vs-ici1-ratio.json"
```
