# T-4702 · Second vs. first interval ratio ln(ICI2 / ICI1) in 5-click Pacific codas (S02)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Pacific coda catalogue; zero listener or next-move claim) · **Frozen plan commit:** `f648f150d3` · **PR:** [#4702](https://github.com/DenisSergeevitch/whales2human/pull/4702)

## Question
In 5-click named-clan Pacific codas (`nclicks == 5`, `len(icis) == 4`) in `S02`, is `ln(ICI2 / ICI1)` systematically nonzero across recording dates and locations?

## Results
| Spec | Units | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive units |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 147 | 6760 | 0.0817 | [0.0428, 0.1226] | 0.0001 | 97/147 |
| `G1` | 75 | 5927 | 0.0483 | [0.0007, 0.1018] | 0.0656 | 49/75 |
| `G2` | 19 | 6760 | 0.0417 | [-0.0173, 0.1014] | 0.1923 | 13/19 |
| `G3` | 48 | 4376 | 0.0180 | [0.0016, 0.0327] | 0.0246 | 37/48 |
| `G4` | 29 | 536 | 0.0327 | [-0.0295, 0.1031] | 0.3757 | 13/29 |

## Interpretation & Scope
- `S02` (`pacific_coda_data.csv`, SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`) is filtered to all 7 named Pacific clans (`REG`, `SH`, `FP`, `PALI`, `PO`, `RI`, `SI`), complete dates (`len(date) >= 8`), and rows with `nclicks == len(icis) + 1` across `ICI1`–`ICI30`.
- `G2` computes each `(loc, date)` score separately (`>= 6` codas) before averaging across dates within each location.
- No discovery or translation check changed. This is a within-coda structural measurement on a reused catalogue with no caller-identity or listener-response claim.

## Strongest Limitation & Next Decisive Test
- Reused `S02` codas lack individual whale identity and synchronous recipient behavioral tracks, so catalogue-level structure cannot separate individual vocal habits from social signaling.
- Next decisive test: measure the same interval structure on newly collected, individually attributed multi-tag recordings with pre-call listener baselines.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=6.939e-18).
```bash
D=$(mktemp -d)
python3 experiments/s02-5click-ici2-vs-ici1-ratio/score.py --self-test
python3 experiments/s02-5click-ici2-vs-ici1-ratio/score.py --data-dir "$DATA_DIR" --json-out "$D/s02-5click-ici2-vs-ici1-ratio.json"
python3 experiments/s02-5click-ici2-vs-ici1-ratio/check.py --data-dir "$DATA_DIR" --json-in "$D/s02-5click-ici2-vs-ici1-ratio.json"
```
