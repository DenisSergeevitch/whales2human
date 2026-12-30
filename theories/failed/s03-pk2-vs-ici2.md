# T-4797 · Second spectral peak (mean_pk2) vs. second interval (ICI2) in Galapagos codas (S03)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Galapagos coda dataset; zero listener or next-move claim) · **Frozen plan commit:** `a9b57b1abe` · **PR:** [#4797](https://github.com/DenisSergeevitch/whales2human/pull/4797)

## Question
Across `S03` Galapagos codas (`>= 3` clicks, finite `mean_pk2`), does `mean_pk2` correlate with `ICI2` across recording dates?

## Results
| Spec | Dates | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive dates |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 23 | 550 | -0.0344 | [-0.1304, 0.0527] | 0.4763 | 11/23 |
| `G1` | 22 | 542 | -0.0327 | [-0.1296, 0.0596] | 0.5217 | 11/22 |
| `G2` | 22 | 391 | -0.0593 | [-0.1593, 0.0354] | 0.2658 | 11/22 |
| `G3` | 19 | 221 | -0.1036 | [-0.2499, 0.0479] | 0.2083 | 7/19 |
| `G4` | 23 | 455 | -0.0465 | [-0.1536, 0.0508] | 0.3893 | 13/23 |

## Interpretation & Scope
- `S03` (`s03_galapagos_2023.csv`, SHA-256 `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d`) is scored across recording dates with density (`G1`), low-mismatch (`G2`), and structural (`G3`/`G4`) guards matching `plan.md` 1-for-1.
- No discovery or translation check changed. This is a within-coda spectral/timing measurement on a reused catalogue with no caller-identity or listener-response claim.

## Strongest Limitation & Next Decisive Test
- Reused `S03` codas lack individual whale identity and synchronous recipient behavioral tracks.
- Next decisive test: measure spectral-peak vs. timing structure on new individually attributed multi-tag recordings with pre-call listener baselines.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=1.388e-17).
```bash
D=$(mktemp -d)
python3 experiments/s03-pk2-vs-ici2/score.py --self-test
python3 experiments/s03-pk2-vs-ici2/score.py --data-dir "$DATA_DIR" --json-out "$D/s03-pk2-vs-ici2.json"
python3 experiments/s03-pk2-vs-ici2/check.py --data-dir "$DATA_DIR" --json-in "$D/s03-pk2-vs-ici2.json"
```
