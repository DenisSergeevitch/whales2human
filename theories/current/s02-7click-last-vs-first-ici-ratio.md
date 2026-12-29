# T-4701 · Closing vs. opening interval ratio ln(ICI6 / ICI1) in 7-click Pacific codas (S02)

**Verdict:** `SUPPORTED` · **Stage:** Stage 3 (reused Pacific coda catalogue; zero listener or next-move claim) · **Frozen plan commit:** `a9d0f3f07d` · **PR:** [#4701](https://github.com/DenisSergeevitch/whales2human/pull/4701)

## Question
In 7-click named-clan Pacific codas (`nclicks == 7`, `len(icis) == 6`) in `S02`, is `ln(ICI6 / ICI1)` systematically nonzero across recording dates and locations?

## Results
| Spec | Units | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive units |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 102 | 2093 | 0.4912 | [0.3779, 0.6158] | 0.0001 | 92/102 |
| `G1` | 33 | 1325 | 0.4606 | [0.2642, 0.6765] | 0.0001 | 29/33 |
| `G2` | 13 | 2088 | 0.7227 | [0.4312, 1.0504] | 0.0008 | 12/13 |
| `G3` | 41 | 897 | 0.1153 | [0.0590, 0.1965] | 0.0001 | 38/41 |
| `G4` | 14 | 209 | 0.9787 | [0.6522, 1.2876] | 0.0003 | 13/14 |

## Interpretation & Scope
- `S02` (`pacific_coda_data.csv`, SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`) is filtered to all 7 named Pacific clans (`REG`, `SH`, `FP`, `PALI`, `PO`, `RI`, `SI`), complete dates (`len(date) >= 8`), and rows with `nclicks == len(icis) + 1` across `ICI1`–`ICI30`.
- `G2` computes each `(loc, date)` score separately (`>= 6` codas) before averaging across dates within each location.
- No discovery or translation check changed. This is a within-coda structural measurement on a reused catalogue with no caller-identity or listener-response claim.

## Strongest Limitation & Next Decisive Test
- Reused `S02` codas lack individual whale identity and synchronous recipient behavioral tracks, so catalogue-level structure cannot separate individual vocal habits from social signaling.
- Next decisive test: measure the same interval structure on newly collected, individually attributed multi-tag recordings with pre-call listener baselines.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=1.665e-16).
```bash
D=$(mktemp -d)
python3 experiments/s02-7click-last-vs-first-ici-ratio/score.py --self-test
python3 experiments/s02-7click-last-vs-first-ici-ratio/score.py --data-dir "$DATA_DIR" --json-out "$D/s02-7click-last-vs-first-ici-ratio.json"
python3 experiments/s02-7click-last-vs-first-ici-ratio/check.py --data-dir "$DATA_DIR" --json-in "$D/s02-7click-last-vs-first-ici-ratio.json"
```
