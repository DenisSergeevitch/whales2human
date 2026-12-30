# T-4822 · Interval CV vs. total duration in 8-click Pacific codas (S02)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Pacific coda catalogue; zero listener or next-move claim) · **Frozen plan commit:** `4254e919e7` · **PR:** [#4822](https://github.com/DenisSergeevitch/whales2human/pull/4822)

## Question
In 8-click named-clan Pacific codas (`nclicks == 8`, `len(icis) == 7`) in `S02`, does scale-invariant within-coda interval CV (`sd(ICIs) / mean(ICIs)`) correlate with total coda duration across dates and locations?

## Results
| Spec | Units | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive units |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 78 | 1817 | -0.1880 | [-0.2956, -0.0754] | 0.0025 | 27/78 |
| `G1` | 26 | 1308 | -0.2242 | [-0.4149, -0.0276] | 0.0396 | 9/26 |
| `G2` | 13 | 1816 | -0.0319 | [-0.2020, 0.1188] | 0.7115 | 8/13 |
| `G3` | 35 | 1099 | -0.5300 | [-0.6179, -0.4395] | 0.0001 | 2/35 |
| `G4` | 12 | 123 | -0.0491 | [-0.3106, 0.1833] | 0.7121 | 7/12 |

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
python3 experiments/s02-8click-cv-vs-duration/score.py --self-test
python3 experiments/s02-8click-cv-vs-duration/score.py --data-dir "$DATA_DIR" --json-out "$D/s02-8click-cv-vs-duration.json"
python3 experiments/s02-8click-cv-vs-duration/check.py --data-dir "$DATA_DIR" --json-in "$D/s02-8click-cv-vs-duration.json"
```
