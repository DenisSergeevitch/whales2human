# T-4743 · Second spectral peak dispersion (meandist_pk2) vs. coda duration in Galapagos codas (S03)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Galapagos coda dataset; zero listener or next-move claim) · **Frozen plan commit:** `71c9e8a0e4` · **PR:** [#4743](https://github.com/DenisSergeevitch/whales2human/pull/4743)

## Question
Across `S03` Galapagos codas (finite `meandist_pk2` and `codadur > 0`), does `meandist_pk2` correlate with `codadur` across recording dates?

## Results
| Spec | Dates | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive dates |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 19 | 222 | 0.1378 | [-0.0290, 0.2982] | 0.1333 | 13/19 |
| `G1` | 3 | 56 | 0.1056 | [-0.0713, 0.3821] | 0.7582 | 2/3 |
| `G2` | 19 | 222 | 0.1378 | [-0.0288, 0.2951] | 0.1334 | 13/19 |
| `G3` | 19 | 222 | 0.1378 | [-0.0324, 0.3046] | 0.1290 | 13/19 |
| `G4` | 16 | 144 | 0.0701 | [-0.1615, 0.2881] | 0.5441 | 9/16 |

## Interpretation & Scope
- `S03` (`s03_galapagos_2023.csv`, SHA-256 `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d`) is scored across recording dates with density (`G1`), low-mismatch (`G2`), and structural (`G3`/`G4`) guards matching `plan.md` 1-for-1.
- No discovery or translation check changed. This is a within-coda spectral/timing measurement on a reused catalogue with no caller-identity or listener-response claim.

## Strongest Limitation & Next Decisive Test
- Reused `S03` codas lack individual whale identity and synchronous recipient behavioral tracks.
- Next decisive test: measure spectral-peak vs. timing structure on new individually attributed multi-tag recordings with pre-call listener baselines.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=2.776e-17).
```bash
D=$(mktemp -d)
python3 experiments/s03-pk2-disp-vs-duration/score.py --self-test
python3 experiments/s03-pk2-disp-vs-duration/score.py --data-dir "$DATA_DIR" --json-out "$D/s03-pk2-disp-vs-duration.json"
python3 experiments/s03-pk2-disp-vs-duration/check.py --data-dir "$DATA_DIR" --json-in "$D/s03-pk2-disp-vs-duration.json"
```
