# T-4773 · Third vs. second interval ratio ln(ICI3 / ICI2) in 4-click Pacific codas (S02)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Pacific coda catalogue; zero listener or next-move claim) · **Frozen plan commit:** `e13647dbef` · **PR:** [#4773](https://github.com/DenisSergeevitch/whales2human/pull/4773)

## Question
In 4-click named-clan Pacific codas (`nclicks == 4`, `len(icis) == 3`) in `S02`, is `ln(ICI3 / ICI2)` systematically nonzero across recording dates and locations?

## Results
| Spec | Units | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive units |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 120 | 3244 | 0.2350 | [0.1536, 0.3184] | 0.0001 | 90/120 |
| `G1` | 56 | 2472 | 0.2077 | [0.0922, 0.3285] | 0.0008 | 41/56 |
| `G2` | 20 | 3239 | 0.2463 | [0.0996, 0.4037] | 0.0038 | 18/20 |
| `G3` | 10 | 118 | 0.0913 | [0.0218, 0.1709] | 0.0380 | 7/10 |
| `G4` | 34 | 811 | 0.3658 | [0.2257, 0.5042] | 0.0001 | 29/34 |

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
python3 experiments/s02-4click-ici3-vs-ici2-ratio/score.py --self-test
python3 experiments/s02-4click-ici3-vs-ici2-ratio/score.py --data-dir "$DATA_DIR" --json-out "$D/s02-4click-ici3-vs-ici2-ratio.json"
python3 experiments/s02-4click-ici3-vs-ici2-ratio/check.py --data-dir "$DATA_DIR" --json-in "$D/s02-4click-ici3-vs-ici2-ratio.json"
```
