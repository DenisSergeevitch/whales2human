# T-4821 · Edge vs. interior interval ratio in 8-click Pacific codas (S02)

**Verdict:** `SUPPORTED` · **Stage:** Stage 3 (reused Pacific coda catalogue; zero listener or next-move claim) · **Frozen plan commit:** `14322e249c` · **PR:** [#4821](https://github.com/DenisSergeevitch/whales2human/pull/4821)

## Question
In 8-click named-clan Pacific codas (`nclicks == 8`, `len(icis) == 7`) in `S02`, is `ln(((ICI1 + ICI7) / 2) / ((ICI2 + ICI3 + ICI4 + ICI5 + ICI6) / 5))` systematically nonzero across recording dates and locations?

## Results
| Spec | Units | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive units |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 78 | 1817 | 0.1383 | [0.0988, 0.1801] | 0.0001 | 68/78 |
| `G1` | 26 | 1308 | 0.1216 | [0.0653, 0.1868] | 0.0003 | 25/26 |
| `G2` | 13 | 1816 | 0.2771 | [0.1643, 0.4077] | 0.0007 | 12/13 |
| `G3` | 35 | 1099 | 0.0219 | [0.0132, 0.0312] | 0.0001 | 31/35 |
| `G4` | 12 | 123 | 0.2306 | [0.1767, 0.2818] | 0.0004 | 12/12 |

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
python3 experiments/s02-8click-edge-vs-interior/score.py --self-test
python3 experiments/s02-8click-edge-vs-interior/score.py --data-dir "$DATA_DIR" --json-out "$D/s02-8click-edge-vs-interior.json"
python3 experiments/s02-8click-edge-vs-interior/check.py --data-dir "$DATA_DIR" --json-in "$D/s02-8click-edge-vs-interior.json"
```
