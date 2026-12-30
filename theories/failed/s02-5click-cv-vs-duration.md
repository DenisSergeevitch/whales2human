# T-4707 · Interval CV vs. total duration in 5-click Pacific codas (S02)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Pacific coda catalogue; zero listener or next-move claim) · **Frozen plan commit:** `ce38a32d0d` · **PR:** [#4707](https://github.com/DenisSergeevitch/whales2human/pull/4707)

## Question
In 5-click named-clan Pacific codas (`nclicks == 5`, `len(icis) == 4`) in `S02`, does scale-invariant within-coda interval CV (`sd(ICIs) / mean(ICIs)`) correlate with total coda duration across dates and locations?

## Results
| Spec | Units | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive units |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 147 | 6760 | -0.1485 | [-0.2170, -0.0777] | 0.0001 | 51/147 |
| `G1` | 75 | 5927 | -0.1641 | [-0.2549, -0.0743] | 0.0005 | 27/75 |
| `G2` | 19 | 6760 | -0.1086 | [-0.2121, 0.0005] | 0.0761 | 6/19 |
| `G3` | 48 | 4376 | -0.3084 | [-0.3973, -0.2185] | 0.0001 | 9/48 |
| `G4` | 29 | 536 | -0.0850 | [-0.2468, 0.0811] | 0.3281 | 12/29 |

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
python3 experiments/s02-5click-cv-vs-duration/score.py --self-test
python3 experiments/s02-5click-cv-vs-duration/score.py --data-dir "$DATA_DIR" --json-out "$D/s02-5click-cv-vs-duration.json"
python3 experiments/s02-5click-cv-vs-duration/check.py --data-dir "$DATA_DIR" --json-in "$D/s02-5click-cv-vs-duration.json"
```
