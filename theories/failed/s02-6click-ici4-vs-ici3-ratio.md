# T-4770 · Fourth vs. third interval ratio ln(ICI4 / ICI3) in 6-click Pacific codas (S02)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Pacific coda catalogue; zero listener or next-move claim) · **Frozen plan commit:** `f7127ccd66` · **PR:** [#4770](https://github.com/DenisSergeevitch/whales2human/pull/4770)

## Question
In 6-click named-clan Pacific codas (`nclicks == 6`, `len(icis) == 5`) in `S02`, is `ln(ICI4 / ICI3)` systematically nonzero across recording dates and locations?

## Results
| Spec | Units | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive units |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 130 | 2909 | 0.2258 | [0.1728, 0.2820] | 0.0001 | 107/130 |
| `G1` | 51 | 2063 | 0.3014 | [0.2021, 0.4110] | 0.0001 | 42/51 |
| `G2` | 22 | 2904 | 0.3084 | [0.2001, 0.4224] | 0.0001 | 20/22 |
| `G3` | 37 | 834 | 0.0065 | [-0.0198, 0.0296] | 0.6528 | 22/37 |
| `G4` | 22 | 288 | 0.1380 | [0.0468, 0.2261] | 0.0067 | 16/22 |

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
python3 experiments/s02-6click-ici4-vs-ici3-ratio/score.py --self-test
python3 experiments/s02-6click-ici4-vs-ici3-ratio/score.py --data-dir "$DATA_DIR" --json-out "$D/s02-6click-ici4-vs-ici3-ratio.json"
python3 experiments/s02-6click-ici4-vs-ici3-ratio/check.py --data-dir "$DATA_DIR" --json-in "$D/s02-6click-ici4-vs-ici3-ratio.json"
```
