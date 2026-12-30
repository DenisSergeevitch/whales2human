# T-4704 · Closing step ratio ln(ICI4 / ICI3) in 5-click Pacific codas (S02)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Pacific coda catalogue; zero listener or next-move claim) · **Frozen plan commit:** `9aad37fa03` · **PR:** [#4704](https://github.com/DenisSergeevitch/whales2human/pull/4704)

## Question
In 5-click named-clan Pacific codas (`nclicks == 5`, `len(icis) == 4`) in `S02`, is `ln(ICI4 / ICI3)` systematically nonzero across recording dates and locations?

## Results
| Spec | Units | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive units |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 147 | 6760 | 0.3008 | [0.2434, 0.3620] | 0.0001 | 116/147 |
| `G1` | 75 | 5927 | 0.2596 | [0.1863, 0.3409] | 0.0001 | 52/75 |
| `G2` | 19 | 6760 | 0.3892 | [0.2694, 0.5266] | 0.0001 | 18/19 |
| `G3` | 48 | 4376 | 0.0082 | [-0.0067, 0.0257] | 0.3734 | 23/48 |
| `G4` | 29 | 536 | 0.2807 | [0.1910, 0.3734] | 0.0001 | 26/29 |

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
python3 experiments/s02-5click-ici4-vs-ici3-ratio/score.py --self-test
python3 experiments/s02-5click-ici4-vs-ici3-ratio/score.py --data-dir "$DATA_DIR" --json-out "$D/s02-5click-ici4-vs-ici3-ratio.json"
python3 experiments/s02-5click-ici4-vs-ici3-ratio/check.py --data-dir "$DATA_DIR" --json-in "$D/s02-5click-ici4-vs-ici3-ratio.json"
```
