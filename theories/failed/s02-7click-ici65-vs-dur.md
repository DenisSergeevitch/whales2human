# T-4897 · Closing step ratio ln(ICI6 / ICI5) vs. total duration in 7-click Pacific codas (S02)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Pacific coda catalogue; zero listener or next-move claim) · **Frozen plan commit:** `3528d0d567` · **PR:** [#4897](https://github.com/DenisSergeevitch/whales2human/pull/4897)

## Question
In 7-click named-clan Pacific codas (`nclicks == 7`, `len(icis) == 6`) in `S02`, does scale-invariant `ln(ICI6 / ICI5)` correlate with total coda duration across dates and locations?

## Results
| Spec | Units | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive units |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 102 | 2093 | -0.1212 | [-0.2072, -0.0331] | 0.0083 | 40/102 |
| `G1` | 33 | 1325 | -0.1821 | [-0.3082, -0.0589] | 0.0089 | 13/33 |
| `G2` | 13 | 2088 | -0.0144 | [-0.1853, 0.1643] | 0.8690 | 5/13 |
| `G3` | 41 | 897 | -0.2904 | [-0.3931, -0.1866] | 0.0001 | 8/41 |
| `G4` | 14 | 209 | 0.1274 | [-0.1402, 0.3850] | 0.3740 | 9/14 |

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
python3 experiments/s02-7click-ici65-vs-dur/score.py --self-test
python3 experiments/s02-7click-ici65-vs-dur/score.py --data-dir "$DATA_DIR" --json-out "$D/s02-7click-ici65-vs-dur.json"
python3 experiments/s02-7click-ici65-vs-dur/check.py --data-dir "$DATA_DIR" --json-in "$D/s02-7click-ici65-vs-dur.json"
```
