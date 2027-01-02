# T-4804 · Fourth vs. third interval ratio ln(ICI4 / ICI3) in 7-click Pacific codas (S02)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Pacific coda catalogue; zero listener or next-move claim) · **Frozen plan commit:** `734c680cdc` · **PR:** [#4804](https://github.com/DenisSergeevitch/whales2human/pull/4804)

## Question
In 7-click named-clan Pacific codas (`nclicks == 7`, `len(icis) == 6`) in `S02`, is `ln(ICI4 / ICI3)` systematically nonzero across recording dates and locations?

## Results
| Spec | Units | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive units |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 102 | 2093 | 0.0885 | [0.0621, 0.1167] | 0.0001 | 81/102 |
| `G1` | 33 | 1325 | 0.1108 | [0.0548, 0.1741] | 0.0001 | 28/33 |
| `G2` | 13 | 2088 | 0.1395 | [0.0828, 0.2008] | 0.0004 | 12/13 |
| `G3` | 41 | 897 | 0.0185 | [0.0031, 0.0399] | 0.0179 | 28/41 |
| `G4` | 14 | 209 | 0.1222 | [0.0729, 0.1736] | 0.0002 | 13/14 |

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
python3 experiments/s02-7click-ici4-vs-ici3-ratio/score.py --self-test
python3 experiments/s02-7click-ici4-vs-ici3-ratio/score.py --data-dir "$DATA_DIR" --json-out "$D/s02-7click-ici4-vs-ici3-ratio.json"
python3 experiments/s02-7click-ici4-vs-ici3-ratio/check.py --data-dir "$DATA_DIR" --json-in "$D/s02-7click-ici4-vs-ici3-ratio.json"
```
