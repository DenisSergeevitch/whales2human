# T-4771 · Interval CV vs. total duration in 6-click Pacific codas (S02)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Pacific coda catalogue; zero listener or next-move claim) · **Frozen plan commit:** `8c65690542` · **PR:** [#4771](https://github.com/DenisSergeevitch/whales2human/pull/4771)

## Question
In 6-click named-clan Pacific codas (`nclicks == 6`, `len(icis) == 5`) in `S02`, does scale-invariant within-coda interval CV (`sd(ICIs) / mean(ICIs)`) correlate with total coda duration across dates and locations?

## Results
| Spec | Units | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive units |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 130 | 2909 | -0.2026 | [-0.2813, -0.1190] | 0.0001 | 38/130 |
| `G1` | 51 | 2063 | -0.2338 | [-0.3568, -0.1067] | 0.0009 | 15/51 |
| `G2` | 22 | 2904 | 0.0734 | [-0.1046, 0.2472] | 0.4377 | 13/22 |
| `G3` | 37 | 834 | -0.3726 | [-0.4719, -0.2725] | 0.0001 | 4/37 |
| `G4` | 22 | 288 | -0.0090 | [-0.2262, 0.2011] | 0.9388 | 11/22 |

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
python3 experiments/s02-6click-cv-vs-duration/score.py --self-test
python3 experiments/s02-6click-cv-vs-duration/score.py --data-dir "$DATA_DIR" --json-out "$D/s02-6click-cv-vs-duration.json"
python3 experiments/s02-6click-cv-vs-duration/check.py --data-dir "$DATA_DIR" --json-in "$D/s02-6click-cv-vs-duration.json"
```
