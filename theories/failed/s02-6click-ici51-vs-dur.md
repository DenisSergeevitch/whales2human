# T-4839 · Closing-to-opening ratio ln(ICI5 / ICI1) vs. duration in 6-click Pacific codas (S02)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Pacific coda catalogue; zero listener or next-move claim) · **Frozen plan commit:** `d1152018f9` · **PR:** [#4839](https://github.com/DenisSergeevitch/whales2human/pull/4839)

## Question
In 6-click named-clan Pacific codas (`nclicks == 6`, `len(icis) == 5`) in `S02`, does scale-invariant `ln(ICI5 / ICI1)` correlate with total coda duration across dates and locations?

## Results
| Spec | Units | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive units |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 130 | 2909 | -0.1681 | [-0.2524, -0.0839] | 0.0004 | 44/130 |
| `G1` | 51 | 2063 | -0.2422 | [-0.3675, -0.1129] | 0.0006 | 16/51 |
| `G2` | 22 | 2904 | 0.0889 | [-0.0690, 0.2545] | 0.3132 | 12/22 |
| `G3` | 37 | 834 | -0.2916 | [-0.3888, -0.1922] | 0.0001 | 5/37 |
| `G4` | 22 | 288 | -0.0603 | [-0.2932, 0.1671] | 0.6187 | 12/22 |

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
python3 experiments/s02-6click-ici51-vs-dur/score.py --self-test
python3 experiments/s02-6click-ici51-vs-dur/score.py --data-dir "$DATA_DIR" --json-out "$D/s02-6click-ici51-vs-dur.json"
python3 experiments/s02-6click-ici51-vs-dur/check.py --data-dir "$DATA_DIR" --json-in "$D/s02-6click-ici51-vs-dur.json"
```
