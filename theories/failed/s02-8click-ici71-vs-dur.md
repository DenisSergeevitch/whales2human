# T-4848 · Closing-to-opening ratio ln(ICI7 / ICI1) vs. duration in 8-click Pacific codas (S02)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Pacific coda catalogue; zero listener or next-move claim) · **Frozen plan commit:** `9eb9b90378` · **PR:** [#4848](https://github.com/DenisSergeevitch/whales2human/pull/4848)

## Question
In 8-click named-clan Pacific codas (`nclicks == 8`, `len(icis) == 7`) in `S02`, does scale-invariant `ln(ICI7 / ICI1)` correlate with total coda duration across dates and locations?

## Results
| Spec | Units | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive units |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 78 | 1817 | -0.2319 | [-0.3462, -0.1171] | 0.0005 | 23/78 |
| `G1` | 26 | 1308 | -0.2108 | [-0.4261, 0.0258] | 0.0805 | 8/26 |
| `G2` | 13 | 1816 | -0.1262 | [-0.3104, 0.0592] | 0.2214 | 5/13 |
| `G3` | 35 | 1099 | -0.5798 | [-0.6615, -0.4897] | 0.0001 | 2/35 |
| `G4` | 12 | 123 | -0.1209 | [-0.3507, 0.0937] | 0.3285 | 5/12 |

## Interpretation & Scope
- `S02` (`pacific_coda_data.csv`, SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`) is filtered to all 7 named Pacific clans (`REG`, `SH`, `FP`, `PALI`, `PO`, `RI`, `SI`), complete dates (`len(date) >= 8`), and rows with `nclicks == len(icis) + 1` across `ICI1`–`ICI30`.
- `G2` computes each `(loc, date)` score separately (`>= 6` codas) before averaging across dates within each location.
- No discovery or translation check changed. This is a within-coda structural measurement on a reused catalogue with no caller-identity or listener-response claim.

## Strongest Limitation & Next Decisive Test
- Reused `S02` codas lack individual whale identity and synchronous recipient behavioral tracks, so catalogue-level structure cannot separate individual vocal habits from social signaling.
- Next decisive test: measure the same interval structure on newly collected, individually attributed multi-tag recordings with pre-call listener baselines.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=6.939e-17).
```bash
D=$(mktemp -d)
python3 experiments/s02-8click-ici71-vs-dur/score.py --self-test
python3 experiments/s02-8click-ici71-vs-dur/score.py --data-dir "$DATA_DIR" --json-out "$D/s02-8click-ici71-vs-dur.json"
python3 experiments/s02-8click-ici71-vs-dur/check.py --data-dir "$DATA_DIR" --json-in "$D/s02-8click-ici71-vs-dur.json"
```
