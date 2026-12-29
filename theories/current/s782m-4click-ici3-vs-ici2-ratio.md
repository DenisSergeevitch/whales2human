# T-4713 · Third vs. second interval ratio ln(ICI3 / ICI2) in 4-click Mediterranean codas (S782M)

**Verdict:** `SUPPORTED` · **Stage:** Stage 3 (reused Mediterranean coda catalogue; zero listener or next-move claim) · **Frozen plan commit:** `6070629ebe` · **PR:** [#4713](https://github.com/DenisSergeevitch/whales2human/pull/4713)

## Question
In clean 4-click Mediterranean codas (`nclicks == 4`, `len(icis) == 3`) in `S782M`, is `ln(ICI3 / ICI2)` systematically nonzero across dates and basins (`BAL` vs. `HEL`)?

## Results
| Spec | Units | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive units |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 78 | 3181 | 0.9115 | [0.8076, 1.0148] | 0.0001 | 78/78 |
| `G1` | 60 | 2998 | 0.9963 | [0.8801, 1.1162] | 0.0001 | 60/60 |
| `G2` | 80 | 3181 | 0.9148 | [0.8110, 1.0231] | 0.0001 | 80/80 |
| `G3` | 40 | 1971 | 0.6377 | [0.6033, 0.6712] | 0.0001 | 40/40 |
| `G4` | 40 | 1210 | 1.1920 | [1.0292, 1.3603] | 0.0001 | 40/40 |

## Interpretation & Scope
- `S782M` (`med.csv`, SHA-256 `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`) is filtered to `codacontam == 'clean'`, excludes the 33 documented duplicate `codanum` rows (`SOURCES.md#s782m-mediterranean-dialects`) and reads basin from `loc` (`BAL` vs. `HEL`), and enforces `nclicks == len(icis) + 1`.
- Pooled dates in `P1`/`G1` combine `BAL` and `HEL` on `2006-07-23` and `2006-07-24`; `G2` separates `(basin, date)` explicitly, and `G3`/`G4` test `BAL` and `HEL` separately.
- No discovery or translation check changed. This is a within-coda structural measurement on a reused catalogue with no caller-identity or listener-response claim.

## Strongest Limitation & Next Decisive Test
- Reused `S782M` codas lack individual whale identity and synchronous recipient behavioral tracks.
- Next decisive test: measure the same interval pattern on newly collected, individually attributed Mediterranean multi-tag recordings with pre-call listener baselines.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=2.220e-16).
```bash
D=$(mktemp -d)
python3 experiments/s782m-4click-ici3-vs-ici2-ratio/score.py --self-test
python3 experiments/s782m-4click-ici3-vs-ici2-ratio/score.py --data-dir "$DATA_DIR" --json-out "$D/s782m-4click-ici3-vs-ici2-ratio.json"
python3 experiments/s782m-4click-ici3-vs-ici2-ratio/check.py --data-dir "$DATA_DIR" --json-in "$D/s782m-4click-ici3-vs-ici2-ratio.json"
```
