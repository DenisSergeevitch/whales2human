# T-4749 · Spectral peak separation (mean_pk2 - mean_pk1) vs. click count in Galapagos codas (S03)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Galapagos coda dataset; zero listener or next-move claim) · **Frozen plan commit:** `de1cb64383` · **PR:** [#4749](https://github.com/DenisSergeevitch/whales2human/pull/4749)

## Question
Across `S03` Galapagos codas (`>= 3` clicks, finite `mean_pk1` and `mean_pk2`), does peak separation (`mean_pk2 - mean_pk1`) correlate with click count across recording dates?

## Results
| Spec | Dates | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive dates |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 23 | 550 | -0.0872 | [-0.1992, 0.0120] | 0.1332 | 10/23 |
| `G1` | 22 | 542 | -0.0499 | [-0.1358, 0.0316] | 0.2666 | 10/22 |
| `G2` | 22 | 391 | -0.0265 | [-0.1341, 0.0796] | 0.6464 | 9/22 |
| `G3` | 19 | 221 | 0.0069 | [-0.0775, 0.0849] | 0.8717 | 9/19 |
| `G4` | 23 | 455 | -0.1073 | [-0.2383, 0.0126] | 0.0998 | 10/23 |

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
python3 experiments/s03-pk-spread-vs-nclicks/score.py --self-test
python3 experiments/s03-pk-spread-vs-nclicks/score.py --data-dir "$DATA_DIR" --json-out "$D/s03-pk-spread-vs-nclicks.json"
python3 experiments/s03-pk-spread-vs-nclicks/check.py --data-dir "$DATA_DIR" --json-in "$D/s03-pk-spread-vs-nclicks.json"
```
