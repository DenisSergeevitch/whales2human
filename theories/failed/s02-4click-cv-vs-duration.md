# T-4817 · Interval CV vs. total duration in 4-click Pacific codas (S02)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Pacific coda catalogue; zero listener or next-move claim) · **Frozen plan commit:** `8e349e7f79` · **PR:** [#4817](https://github.com/DenisSergeevitch/whales2human/pull/4817)

## Question
In 4-click named-clan Pacific codas (`nclicks == 4`, `len(icis) == 3`) in `S02`, does scale-invariant within-coda interval CV (`sd(ICIs) / mean(ICIs)`) correlate with total coda duration across dates and locations?

## Results
| Spec | Units | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive units |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 120 | 3244 | 0.0339 | [-0.0388, 0.1077] | 0.3653 | 65/120 |
| `G1` | 56 | 2472 | 0.0736 | [-0.0213, 0.1682] | 0.1303 | 33/56 |
| `G2` | 20 | 3239 | -0.0437 | [-0.1831, 0.0924] | 0.5422 | 10/20 |
| `G3` | 10 | 118 | -0.1777 | [-0.4169, 0.0821] | 0.2258 | 4/10 |
| `G4` | 34 | 811 | 0.1318 | [-0.0179, 0.2850] | 0.1054 | 21/34 |

## Interpretation & Scope
- `S02` (`pacific_coda_data.csv`, SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`) is filtered to all 7 named Pacific clans (`REG`, `SH`, `FP`, `PALI`, `PO`, `RI`, `SI`), complete dates (`len(date) >= 8`), and rows with `nclicks == len(icis) + 1` across `ICI1`–`ICI30`.
- `G2` computes each `(loc, date)` score separately (`>= 6` codas) before averaging across dates within each location.
- No discovery or translation check changed. This is a within-coda structural measurement on a reused catalogue with no caller-identity or listener-response claim.

## Strongest Limitation & Next Decisive Test
- Reused `S02` codas lack individual whale identity and synchronous recipient behavioral tracks, so catalogue-level structure cannot separate individual vocal habits from social signaling.
- Next decisive test: measure the same interval structure on newly collected, individually attributed multi-tag recordings with pre-call listener baselines.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=2.776e-17).
```bash
D=$(mktemp -d)
python3 experiments/s02-4click-cv-vs-duration/score.py --self-test
python3 experiments/s02-4click-cv-vs-duration/score.py --data-dir "$DATA_DIR" --json-out "$D/s02-4click-cv-vs-duration.json"
python3 experiments/s02-4click-cv-vs-duration/check.py --data-dir "$DATA_DIR" --json-in "$D/s02-4click-cv-vs-duration.json"
```
