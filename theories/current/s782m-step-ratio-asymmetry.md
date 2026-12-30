# T-4717 · Mean log adjacent-interval step ratio in Mediterranean codas (S782M)

**Verdict:** `SUPPORTED` · **Stage:** Stage 3 (reused Mediterranean coda catalogue; zero listener or next-move claim) · **Frozen plan commit:** `e747271398` · **PR:** [#4717](https://github.com/DenisSergeevitch/whales2human/pull/4717)

## Question
Across clean Mediterranean codas (`>= 4` clicks, `nclicks == len(icis) + 1`) in `S782M`, is the mean log adjacent-interval step ratio `mean(ln(ICI_{k+1} / ICI_k))` systematically nonzero across dates and basins (`BAL` vs. `HEL`)?

## Results
| Spec | Units | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive units |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 81 | 4344 | 0.3912 | [0.3518, 0.4301] | 0.0001 | 81/81 |
| `G1` | 67 | 4201 | 0.4056 | [0.3615, 0.4509] | 0.0001 | 67/67 |
| `G2` | 83 | 4344 | 0.3924 | [0.3557, 0.4313] | 0.0001 | 83/83 |
| `G3` | 42 | 2150 | 0.3010 | [0.2784, 0.3247] | 0.0001 | 42/42 |
| `G4` | 41 | 2194 | 0.4860 | [0.4242, 0.5494] | 0.0001 | 41/41 |

## Interpretation & Scope
- `S782M` (`med.csv`, SHA-256 `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`) is filtered to `codacontam == 'clean'`, excludes the 33 documented duplicate `codanum` rows (`SOURCES.md#s782m-mediterranean-dialects`) and reads basin from `loc` (`BAL` vs. `HEL`), and enforces `nclicks == len(icis) + 1`.
- Pooled dates in `P1`/`G1` combine `BAL` and `HEL` on `2006-07-23` and `2006-07-24`; `G2` separates `(basin, date)` explicitly, and `G3`/`G4` test `BAL` and `HEL` separately.
- Mathematical identity: for a coda with `m` intervals, `mean(ln(ICI_{k+1} / ICI_k)) = ln(ICI_last / ICI_1) / (m - 1)`, so all interior interval changes cancel identically and the statistic depends only on the first and last intervals.
- No discovery or translation check changed. This is a within-coda structural measurement on a reused catalogue with no caller-identity or listener-response claim.

## Strongest Limitation & Next Decisive Test
- Reused `S782M` codas lack individual whale identity and synchronous recipient behavioral tracks.
- Next decisive test: measure the same interval pattern on newly collected, individually attributed Mediterranean multi-tag recordings with pre-call listener baselines.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=5.551e-17).
```bash
D=$(mktemp -d)
python3 experiments/s782m-step-ratio-asymmetry/score.py --self-test
python3 experiments/s782m-step-ratio-asymmetry/score.py --data-dir "$DATA_DIR" --json-out "$D/s782m-step-ratio-asymmetry.json"
python3 experiments/s782m-step-ratio-asymmetry/check.py --data-dir "$DATA_DIR" --json-in "$D/s782m-step-ratio-asymmetry.json"
```
