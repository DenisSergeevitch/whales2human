# T-4715 · Log max-to-min interval ratio vs. duration in Mediterranean codas (S782M)

**Verdict:** `SUPPORTED` · **Stage:** Stage 3 (reused Mediterranean coda catalogue; zero listener or next-move claim) · **Frozen plan commit:** `2effc444e6` · **PR:** [#4715](https://github.com/DenisSergeevitch/whales2human/pull/4715)

## Question
Across clean Mediterranean codas (`>= 4` clicks, `nclicks == len(icis) + 1`) in `S782M`, does scale-invariant log interval range ratio `ln(max(ICIs) / min(ICIs))` correlate with total coda duration across dates and basins?

## Results
| Spec | Units | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive units |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 81 | 4344 | -0.2349 | [-0.3315, -0.1366] | 0.0001 | 23/81 |
| `G1` | 67 | 4201 | -0.2706 | [-0.3585, -0.1808] | 0.0001 | 16/67 |
| `G2` | 83 | 4344 | -0.2231 | [-0.3164, -0.1290] | 0.0001 | 24/83 |
| `G3` | 42 | 2150 | -0.2618 | [-0.4072, -0.1052] | 0.0017 | 12/42 |
| `G4` | 41 | 2194 | -0.1835 | [-0.2879, -0.0690] | 0.0025 | 12/41 |

## Interpretation & Scope
- `S782M` (`med.csv`, SHA-256 `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`) is filtered to `codacontam == 'clean'`, excludes the 33 documented duplicate `codanum` rows (`SOURCES.md#s782m-mediterranean-dialects`) and reads basin from `loc` (`BAL` vs. `HEL`), and enforces `nclicks == len(icis) + 1`.
- Pooled dates in `P1`/`G1` combine `BAL` and `HEL` on `2006-07-23` and `2006-07-24`; `G2` separates `(basin, date)` explicitly, and `G3`/`G4` test `BAL` and `HEL` separately.
- No discovery or translation check changed. This is a within-coda structural measurement on a reused catalogue with no caller-identity or listener-response claim.

## Strongest Limitation & Next Decisive Test
- Reused `S782M` codas lack individual whale identity and synchronous recipient behavioral tracks.
- Next decisive test: measure the same interval pattern on newly collected, individually attributed Mediterranean multi-tag recordings with pre-call listener baselines.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=5.551e-17).
```bash
D=$(mktemp -d)
python3 experiments/s782m-max-min-ratio-vs-duration/score.py --self-test
python3 experiments/s782m-max-min-ratio-vs-duration/score.py --data-dir "$DATA_DIR" --json-out "$D/s782m-max-min-ratio-vs-duration.json"
python3 experiments/s782m-max-min-ratio-vs-duration/check.py --data-dir "$DATA_DIR" --json-in "$D/s782m-max-min-ratio-vs-duration.json"
```
