# T-4803 · Third vs. second interval ratio ln(ICI3 / ICI2) in 7-click Pacific codas (S02)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Pacific coda catalogue; zero listener or next-move claim) · **Frozen plan commit:** `afe19aa48f` · **PR:** [#4803](https://github.com/DenisSergeevitch/whales2human/pull/4803)

## Question
In 7-click named-clan Pacific codas (`nclicks == 7`, `len(icis) == 6`) in `S02`, is `ln(ICI3 / ICI2)` systematically nonzero across recording dates and locations?

## Results
| Spec | Units | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive units |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 102 | 2093 | 0.1095 | [0.0679, 0.1550] | 0.0001 | 70/102 |
| `G1` | 33 | 1325 | 0.1429 | [0.0639, 0.2361] | 0.0009 | 21/33 |
| `G2` | 13 | 2088 | 0.2234 | [0.0986, 0.3715] | 0.0037 | 11/13 |
| `G3` | 41 | 897 | 0.0355 | [0.0061, 0.0820] | 0.0050 | 30/41 |
| `G4` | 14 | 209 | 0.2750 | [0.0672, 0.4942] | 0.0373 | 9/14 |

## Interpretation & Scope
- `S02` (`pacific_coda_data.csv`, SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`) is filtered to all 7 named Pacific clans (`REG`, `SH`, `FP`, `PALI`, `PO`, `RI`, `SI`), complete dates (`len(date) >= 8`), and rows with `nclicks == len(icis) + 1` across `ICI1`–`ICI30`.
- `G2` computes each `(loc, date)` score separately (`>= 6` codas) before averaging across dates within each location.
- No discovery or translation check changed. This is a within-coda structural measurement on a reused catalogue with no caller-identity or listener-response claim.

## Strongest Limitation & Next Decisive Test
- Reused `S02` codas lack individual whale identity and synchronous recipient behavioral tracks, so catalogue-level structure cannot separate individual vocal habits from social signaling.
- Next decisive test: measure the same interval structure on newly collected, individually attributed multi-tag recordings with pre-call listener baselines.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=0.000e+00).
```bash
D=$(mktemp -d)
python3 experiments/s02-7click-ici3-vs-ici2-ratio/score.py --self-test
python3 experiments/s02-7click-ici3-vs-ici2-ratio/score.py --data-dir "$DATA_DIR" --json-out "$D/s02-7click-ici3-vs-ici2-ratio.json"
python3 experiments/s02-7click-ici3-vs-ici2-ratio/check.py --data-dir "$DATA_DIR" --json-in "$D/s02-7click-ici3-vs-ici2-ratio.json"
```
