# T-4744 · First spectral peak (mean_pk1) vs. second interval (ICI2) in Galapagos codas (S03)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Galapagos coda dataset; zero listener or next-move claim) · **Frozen plan commit:** `3ab7c1f73f` · **PR:** [#4744](https://github.com/DenisSergeevitch/whales2human/pull/4744)

## Question
Across `S03` Galapagos codas (`>= 3` clicks, positive `ICI2`, finite `mean_pk1`), does `mean_pk1` correlate with `ICI2` across recording dates?

## Results
| Spec | Dates | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive dates |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 23 | 685 | -0.1285 | [-0.2366, -0.0167] | 0.0426 | 8/23 |
| `G1` | 22 | 677 | -0.1030 | [-0.2078, 0.0072] | 0.0768 | 8/22 |
| `G2` | 22 | 526 | -0.1057 | [-0.2153, 0.0024] | 0.0808 | 7/22 |
| `G3` | 22 | 367 | -0.1409 | [-0.2680, -0.0092] | 0.0566 | 9/22 |
| `G4` | 23 | 563 | -0.1023 | [-0.2282, 0.0203] | 0.1312 | 10/23 |

## Interpretation & Scope
- `S03` (`s03_galapagos_2023.csv`, SHA-256 `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d`) is scored across recording dates with density (`G1`), low-mismatch (`G2`), and structural (`G3`/`G4`) guards matching `plan.md` 1-for-1.
- Guard definitions: `G3` filters by vowel assignment (`autovbycoda in {'a', 'i'}`) and `G4` filters by click count (`>= 4` clicks).
- No discovery or translation check changed. This is a within-coda spectral/timing measurement on a reused catalogue with no caller-identity or listener-response claim.

## Strongest Limitation & Next Decisive Test
- Reused `S03` codas lack individual whale identity and synchronous recipient behavioral tracks.
- Next decisive test: measure spectral-peak vs. timing structure on new individually attributed multi-tag recordings with pre-call listener baselines.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=2.776e-17).
```bash
D=$(mktemp -d)
python3 experiments/s03-pk1-vs-ici2/score.py --self-test
python3 experiments/s03-pk1-vs-ici2/score.py --data-dir "$DATA_DIR" --json-out "$D/s03-pk1-vs-ici2.json"
python3 experiments/s03-pk1-vs-ici2/check.py --data-dir "$DATA_DIR" --json-in "$D/s03-pk1-vs-ici2.json"
```
