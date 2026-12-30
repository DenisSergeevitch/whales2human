# T-4895 · Log ratio ln(ICI5 / ICI4) vs. total duration in 6-click Pacific codas (S02)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Pacific coda catalogue; zero listener or next-move claim) · **Frozen plan commit:** `30adeef37a` · **PR:** [#4895](https://github.com/DenisSergeevitch/whales2human/pull/4895)

## Question
In 6-click named-clan Pacific codas (`nclicks == 6`, `len(icis) == 5`) in `S02`, does scale-invariant `ln(ICI5 / ICI4)` correlate with total coda duration across dates and locations?

## Results
| Spec | Units | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive units |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 130 | 2909 | -0.1696 | [-0.2413, -0.0970] | 0.0001 | 44/130 |
| `G1` | 51 | 2063 | -0.2415 | [-0.3483, -0.1284] | 0.0003 | 16/51 |
| `G2` | 22 | 2904 | -0.0749 | [-0.1995, 0.0621] | 0.2683 | 8/22 |
| `G3` | 37 | 834 | -0.1822 | [-0.2967, -0.0742] | 0.0045 | 13/37 |
| `G4` | 22 | 288 | -0.0947 | [-0.2937, 0.1058] | 0.3664 | 9/22 |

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
python3 experiments/s02-6click-ici54-vs-dur/score.py --self-test
python3 experiments/s02-6click-ici54-vs-dur/score.py --data-dir "$DATA_DIR" --json-out "$D/s02-6click-ici54-vs-dur.json"
python3 experiments/s02-6click-ici54-vs-dur/check.py --data-dir "$DATA_DIR" --json-in "$D/s02-6click-ici54-vs-dur.json"
```
