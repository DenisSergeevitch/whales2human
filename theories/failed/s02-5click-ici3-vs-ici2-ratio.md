# T-4703 · Interior step ratio ln(ICI3 / ICI2) in 5-click Pacific codas (S02)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Pacific coda catalogue; zero listener or next-move claim) · **Frozen plan commit:** `0fbf744518` · **PR:** [#4703](https://github.com/DenisSergeevitch/whales2human/pull/4703)

## Question
In 5-click named-clan Pacific codas (`nclicks == 5`, `len(icis) == 4`) in `S02`, is `ln(ICI3 / ICI2)` systematically nonzero across recording dates and locations?

## Results
| Spec | Units | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive units |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 147 | 6760 | 0.1182 | [0.0800, 0.1565] | 0.0001 | 93/147 |
| `G1` | 75 | 5927 | 0.1075 | [0.0548, 0.1636] | 0.0002 | 44/75 |
| `G2` | 19 | 6760 | 0.1462 | [0.0729, 0.2203] | 0.0019 | 17/19 |
| `G3` | 48 | 4376 | -0.0223 | [-0.0294, -0.0158] | 0.0001 | 9/48 |
| `G4` | 29 | 536 | 0.1519 | [0.0501, 0.2589] | 0.0079 | 22/29 |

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
python3 experiments/s02-5click-ici3-vs-ici2-ratio/score.py --self-test
python3 experiments/s02-5click-ici3-vs-ici2-ratio/score.py --data-dir "$DATA_DIR" --json-out "$D/s02-5click-ici3-vs-ici2-ratio.json"
python3 experiments/s02-5click-ici3-vs-ici2-ratio/check.py --data-dir "$DATA_DIR" --json-in "$D/s02-5click-ici3-vs-ici2-ratio.json"
```
