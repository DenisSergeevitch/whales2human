# T-4700 · Edge vs. interior interval ratio in 7-click Pacific codas (S02)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Pacific coda catalogue; zero listener or next-move claim) · **Frozen plan commit:** `6ebd68c73a` · **PR:** [#4700](https://github.com/DenisSergeevitch/whales2human/pull/4700)

## Question
In 7-click named-clan Pacific codas (`nclicks == 7`, `len(icis) == 6`) in `S02`, is the log edge-to-interior interval ratio `ln(((ICI1 + ICI6) / 2) / ((ICI2 + ICI3 + ICI4 + ICI5) / 4))` systematically nonzero across recording dates and locations?

## Results
| Spec | Units | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive units |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 102 | 2093 | 0.1129 | [0.0689, 0.1573] | 0.0001 | 77/102 |
| `G1` | 33 | 1325 | 0.0540 | [-0.0284, 0.1375] | 0.2234 | 22/33 |
| `G2` | 13 | 2088 | 0.1876 | [0.0790, 0.2933] | 0.0068 | 11/13 |
| `G3` | 41 | 897 | 0.0205 | [0.0060, 0.0374] | 0.0044 | 33/41 |
| `G4` | 14 | 209 | 0.2860 | [0.1895, 0.3807] | 0.0002 | 13/14 |

## Interpretation & Scope
- `S02` (`pacific_coda_data.csv`, SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`) is filtered to all 7 named Pacific clans (`REG`, `SH`, `FP`, `PALI`, `PO`, `RI`, `SI`), complete dates (`len(date) >= 8`), and rows with `nclicks == len(icis) + 1` across `ICI1`–`ICI30`.
- `G2` computes each `(loc, date)` score separately (`>= 6` codas) before averaging across dates within each location.
- No discovery or translation check changed. This is a within-coda structural measurement on a reused catalogue with no caller-identity or listener-response claim.

## Strongest Limitation & Next Decisive Test
- Reused `S02` codas lack individual whale identity and synchronous recipient behavioral tracks, so catalogue-level structure cannot separate individual vocal habits from social signaling.
- Next decisive test: measure the same interval structure on newly collected, individually attributed multi-tag recordings with pre-call listener baselines.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=1.388e-17).
```bash
D=$(mktemp -d)
python3 experiments/s02-7click-edge-vs-interior-ratio/score.py --self-test
python3 experiments/s02-7click-edge-vs-interior-ratio/score.py --data-dir "$DATA_DIR" --json-out "$D/s02-7click-edge-vs-interior-ratio.json"
python3 experiments/s02-7click-edge-vs-interior-ratio/check.py --data-dir "$DATA_DIR" --json-in "$D/s02-7click-edge-vs-interior-ratio.json"
```
