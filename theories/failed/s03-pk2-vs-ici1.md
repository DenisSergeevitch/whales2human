# T-4796 · Second spectral peak (mean_pk2) vs. opening interval (ICI1) in Galapagos codas (S03)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Galapagos coda dataset; zero listener or next-move claim) · **Frozen plan commit:** `0cb0ad831a` · **PR:** [#4796](https://github.com/DenisSergeevitch/whales2human/pull/4796)

## Question
Across `S03` Galapagos codas (`>= 3` clicks, finite `mean_pk2`), does `mean_pk2` correlate with `ICI1` across recording dates?

## Results
| Spec | Dates | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive dates |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 23 | 550 | -0.0759 | [-0.1567, -0.0002] | 0.0754 | 10/23 |
| `G1` | 22 | 542 | -0.0761 | [-0.1592, 0.0025] | 0.0917 | 10/22 |
| `G2` | 22 | 391 | -0.1176 | [-0.2225, -0.0215] | 0.0373 | 6/22 |
| `G3` | 19 | 221 | -0.0936 | [-0.1950, 0.0063] | 0.0860 | 5/19 |
| `G4` | 23 | 455 | -0.0558 | [-0.1489, 0.0386] | 0.2698 | 12/23 |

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
python3 experiments/s03-pk2-vs-ici1/score.py --self-test
python3 experiments/s03-pk2-vs-ici1/score.py --data-dir "$DATA_DIR" --json-out "$D/s03-pk2-vs-ici1.json"
python3 experiments/s03-pk2-vs-ici1/check.py --data-dir "$DATA_DIR" --json-in "$D/s03-pk2-vs-ici1.json"
```
