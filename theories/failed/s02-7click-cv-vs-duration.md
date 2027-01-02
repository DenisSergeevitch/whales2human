# T-4819 · Interval CV vs. total duration in 7-click Pacific codas (S02)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Pacific coda catalogue; zero listener or next-move claim) · **Frozen plan commit:** `d1540c9ad6` · **PR:** [#4819](https://github.com/DenisSergeevitch/whales2human/pull/4819)

## Question
In 7-click named-clan Pacific codas (`nclicks == 7`, `len(icis) == 6`) in `S02`, does scale-invariant within-coda interval CV (`sd(ICIs) / mean(ICIs)`) correlate with total coda duration across dates and locations?

## Results
| Spec | Units | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive units |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 102 | 2093 | -0.0602 | [-0.1546, 0.0343] | 0.2157 | 44/102 |
| `G1` | 33 | 1325 | -0.0828 | [-0.2367, 0.0716] | 0.3116 | 15/33 |
| `G2` | 13 | 2088 | 0.0903 | [-0.1383, 0.2992] | 0.4471 | 9/13 |
| `G3` | 41 | 897 | -0.4078 | [-0.4930, -0.3190] | 0.0001 | 3/41 |
| `G4` | 14 | 209 | 0.1571 | [-0.0984, 0.4190] | 0.2639 | 8/14 |

## Interpretation & Scope
- `S02` (`pacific_coda_data.csv`, SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`) is filtered to all 7 named Pacific clans (`REG`, `SH`, `FP`, `PALI`, `PO`, `RI`, `SI`), complete dates (`len(date) >= 8`), and rows with `nclicks == len(icis) + 1` across `ICI1`–`ICI30`.
- `G2` computes each `(loc, date)` score separately (`>= 6` codas) before averaging across dates within each location.
- No discovery or translation check changed. This is a within-coda structural measurement on a reused catalogue with no caller-identity or listener-response claim.

## Strongest Limitation & Next Decisive Test
- Reused `S02` codas lack individual whale identity and synchronous recipient behavioral tracks, so catalogue-level structure cannot separate individual vocal habits from social signaling.
- Next decisive test: measure the same interval structure on newly collected, individually attributed multi-tag recordings with pre-call listener baselines.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=1.110e-16).
```bash
D=$(mktemp -d)
python3 experiments/s02-7click-cv-vs-duration/score.py --self-test
python3 experiments/s02-7click-cv-vs-duration/score.py --data-dir "$DATA_DIR" --json-out "$D/s02-7click-cv-vs-duration.json"
python3 experiments/s02-7click-cv-vs-duration/check.py --data-dir "$DATA_DIR" --json-in "$D/s02-7click-cv-vs-duration.json"
```
