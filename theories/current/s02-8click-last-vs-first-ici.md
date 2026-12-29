# T-4820 · Closing vs. opening interval ratio ln(ICI7 / ICI1) in 8-click Pacific codas (S02)

**Verdict:** `SUPPORTED` · **Stage:** Stage 3 (reused Pacific coda catalogue; zero listener or next-move claim) · **Frozen plan commit:** `f980760795` · **PR:** [#4820](https://github.com/DenisSergeevitch/whales2human/pull/4820)

## Question
In 8-click named-clan Pacific codas (`nclicks == 8`, `len(icis) == 7`) in `S02`, is `ln(ICI7 / ICI1)` systematically nonzero across recording dates and locations?

## Results
| Spec | Units | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive units |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 78 | 1817 | 0.4808 | [0.3664, 0.6017] | 0.0001 | 78/78 |
| `G1` | 26 | 1308 | 0.4075 | [0.2158, 0.6369] | 0.0001 | 26/26 |
| `G2` | 13 | 1816 | 0.9859 | [0.7483, 1.2395] | 0.0003 | 13/13 |
| `G3` | 35 | 1099 | 0.0947 | [0.0769, 0.1140] | 0.0001 | 35/35 |
| `G4` | 12 | 123 | 0.9919 | [0.7217, 1.2648] | 0.0007 | 12/12 |

## Interpretation & Scope
- `S02` (`pacific_coda_data.csv`, SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`) is filtered to all 7 named Pacific clans (`REG`, `SH`, `FP`, `PALI`, `PO`, `RI`, `SI`), complete dates (`len(date) >= 8`), and rows with `nclicks == len(icis) + 1` across `ICI1`–`ICI30`.
- `G2` computes each `(loc, date)` score separately (`>= 6` codas) before averaging across dates within each location.
- No discovery or translation check changed. This is a within-coda structural measurement on a reused catalogue with no caller-identity or listener-response claim.

## Strongest Limitation & Next Decisive Test
- Reused `S02` codas lack individual whale identity and synchronous recipient behavioral tracks, so catalogue-level structure cannot separate individual vocal habits from social signaling.
- Next decisive test: measure the same interval structure on newly collected, individually attributed multi-tag recordings with pre-call listener baselines.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=1.110e-16).
```bash
D=$(mktemp -d)
python3 experiments/s02-8click-last-vs-first-ici/score.py --self-test
python3 experiments/s02-8click-last-vs-first-ici/score.py --data-dir "$DATA_DIR" --json-out "$D/s02-8click-last-vs-first-ici.json"
python3 experiments/s02-8click-last-vs-first-ici/check.py --data-dir "$DATA_DIR" --json-in "$D/s02-8click-last-vs-first-ici.json"
```
