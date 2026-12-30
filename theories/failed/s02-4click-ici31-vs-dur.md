# T-4837 · Closing-to-opening ratio ln(ICI3 / ICI1) vs. duration in 4-click Pacific codas (S02)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Pacific coda catalogue; zero listener or next-move claim) · **Frozen plan commit:** `ba96bc9e48` · **PR:** [#4837](https://github.com/DenisSergeevitch/whales2human/pull/4837)

## Question
In 4-click named-clan Pacific codas (`nclicks == 4`, `len(icis) == 3`) in `S02`, does scale-invariant `ln(ICI3 / ICI1)` correlate with total coda duration across dates and locations?

## Results
| Spec | Units | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive units |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 120 | 3244 | -0.0118 | [-0.0922, 0.0674] | 0.7756 | 63/120 |
| `G1` | 56 | 2472 | -0.0283 | [-0.1363, 0.0771] | 0.6116 | 31/56 |
| `G2` | 20 | 3239 | -0.0850 | [-0.2419, 0.0651] | 0.3156 | 11/20 |
| `G3` | 10 | 118 | 0.1613 | [-0.1111, 0.4171] | 0.2798 | 6/10 |
| `G4` | 34 | 811 | 0.1187 | [-0.0311, 0.2658] | 0.1313 | 23/34 |

## Interpretation & Scope
- `S02` (`pacific_coda_data.csv`, SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`) is filtered to all 7 named Pacific clans (`REG`, `SH`, `FP`, `PALI`, `PO`, `RI`, `SI`), complete dates (`len(date) >= 8`), and rows with `nclicks == len(icis) + 1` across `ICI1`–`ICI30`.
- `G2` computes each `(loc, date)` score separately (`>= 6` codas) before averaging across dates within each location.
- No discovery or translation check changed. This is a within-coda structural measurement on a reused catalogue with no caller-identity or listener-response claim.

## Strongest Limitation & Next Decisive Test
- Reused `S02` codas lack individual whale identity and synchronous recipient behavioral tracks, so catalogue-level structure cannot separate individual vocal habits from social signaling.
- Next decisive test: measure the same interval structure on newly collected, individually attributed multi-tag recordings with pre-call listener baselines.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=1.735e-17).
```bash
D=$(mktemp -d)
python3 experiments/s02-4click-ici31-vs-dur/score.py --self-test
python3 experiments/s02-4click-ici31-vs-dur/score.py --data-dir "$DATA_DIR" --json-out "$D/s02-4click-ici31-vs-dur.json"
python3 experiments/s02-4click-ici31-vs-dur/check.py --data-dir "$DATA_DIR" --json-in "$D/s02-4click-ici31-vs-dur.json"
```
