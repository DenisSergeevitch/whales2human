# T-4742 · Second spectral peak (mean_pk2) vs. click count in Galapagos codas (S03)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Galapagos coda dataset; zero listener or next-move claim) · **Frozen plan commit:** `3f3d303e53` · **PR:** [#4742](https://github.com/DenisSergeevitch/whales2human/pull/4742)

## Question
Across `S03` Galapagos codas (`>= 3` clicks, finite `mean_pk2`), does `mean_pk2` correlate with click count across recording dates?

## Results
| Spec | Dates | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive dates |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 23 | 550 | -0.0918 | [-0.2178, 0.0329] | 0.1711 | 6/23 |
| `G1` | 22 | 542 | -0.0591 | [-0.1691, 0.0524] | 0.3142 | 6/22 |
| `G2` | 22 | 391 | -0.0246 | [-0.1287, 0.0823] | 0.6627 | 9/22 |
| `G3` | 19 | 221 | 0.0272 | [-0.1004, 0.1515] | 0.6790 | 9/19 |
| `G4` | 23 | 455 | -0.1413 | [-0.2788, -0.0130] | 0.0579 | 8/23 |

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
python3 experiments/s03-pk2-vs-nclicks/score.py --self-test
python3 experiments/s03-pk2-vs-nclicks/score.py --data-dir "$DATA_DIR" --json-out "$D/s03-pk2-vs-nclicks.json"
python3 experiments/s03-pk2-vs-nclicks/check.py --data-dir "$DATA_DIR" --json-in "$D/s03-pk2-vs-nclicks.json"
```
