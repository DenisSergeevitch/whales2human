# T-4715 · Log max-to-min interval ratio vs. duration in Mediterranean codas (S782M)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Mediterranean coda catalogue; zero listener or next-move claim) · **Frozen plan commit:** `2effc444e6` · **PR:** [#4715](https://github.com/DenisSergeevitch/whales2human/pull/4715)

## Question
Across clean Mediterranean codas (`>= 4` clicks, `nclicks == len(icis) + 1`) in `S782M`, does scale-invariant log interval range ratio `ln(max(ICIs) / min(ICIs))` correlate with total coda duration across dates and basins?

## Results
| Spec | Units | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive units |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 80 | 4007 | -0.2292 | [-0.3283, -0.1318] | 0.0001 | 24/80 |
| `G1` | 66 | 3864 | -0.2642 | [-0.3586, -0.1687] | 0.0001 | 17/66 |
| `G2` | 80 | 4007 | -0.2292 | [-0.3274, -0.1316] | 0.0002 | 24/80 |
| `G3` | 0 | 0 | NA | NA | NA | 0/0 |
| `G4` | 0 | 0 | NA | NA | NA | 0/0 |

## Interpretation & Scope
- `S782M` (`med.csv`, SHA-256 `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`) is filtered to `codacontam == 'clean'`, excludes `MED_DUPS`, and enforces `nclicks == len(icis) + 1`.
- Pooled dates in `P1`/`G1` combine `BAL` and `HEL` on `2006-07-23` and `2006-07-24`; `G2` separates `(basin, date)` explicitly, and `G3`/`G4` test `BAL` and `HEL` separately.
- No discovery or translation check changed. This is a within-coda structural measurement on a reused catalogue with no caller-identity or listener-response claim.

## Strongest Limitation & Next Decisive Test
- Reused `S782M` codas lack individual whale identity and synchronous recipient behavioral tracks.
- Next decisive test: measure the same interval pattern on newly collected, individually attributed Mediterranean multi-tag recordings with pre-call listener baselines.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=0.000e+00`).
```bash
python3 experiments/s782m-max-min-ratio-vs-duration/score.py --self-test
python3 experiments/s782m-max-min-ratio-vs-duration/score.py --data-dir "$DATA_DIR" --json-out /tmp/s782m-max-min-ratio-vs-duration.json
python3 experiments/s782m-max-min-ratio-vs-duration/check.py --data-dir "$DATA_DIR" --json-in /tmp/s782m-max-min-ratio-vs-duration.json
```
