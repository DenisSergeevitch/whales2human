# T-4805 · Fifth vs. fourth interval ratio ln(ICI5 / ICI4) in 7-click Pacific codas (S02)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Pacific coda catalogue; zero listener or next-move claim) · **Frozen plan commit:** `4fde3331bb` · **PR:** [#4805](https://github.com/DenisSergeevitch/whales2human/pull/4805)

## Question
In 7-click named-clan Pacific codas (`nclicks == 7`, `len(icis) == 6`) in `S02`, is `ln(ICI5 / ICI4)` systematically nonzero across recording dates and locations?

## Results
| Spec | Units | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive units |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 102 | 2093 | 0.0751 | [0.0308, 0.1207] | 0.0007 | 76/102 |
| `G1` | 33 | 1325 | 0.0337 | [-0.0549, 0.1220] | 0.4570 | 24/33 |
| `G2` | 13 | 2088 | 0.1106 | [0.0316, 0.1890] | 0.0257 | 11/13 |
| `G3` | 41 | 897 | 0.0149 | [0.0048, 0.0284] | 0.0032 | 30/41 |
| `G4` | 14 | 209 | 0.1690 | [0.0647, 0.2642] | 0.0093 | 11/14 |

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
python3 experiments/s02-7click-ici5-vs-ici4-ratio/score.py --self-test
python3 experiments/s02-7click-ici5-vs-ici4-ratio/score.py --data-dir "$DATA_DIR" --json-out "$D/s02-7click-ici5-vs-ici4-ratio.json"
python3 experiments/s02-7click-ici5-vs-ici4-ratio/check.py --data-dir "$DATA_DIR" --json-in "$D/s02-7click-ici5-vs-ici4-ratio.json"
```
