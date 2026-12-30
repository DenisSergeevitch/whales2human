# T-4798 · Second spectral peak (mean_pk2) vs. mean inter-click interval in Galapagos codas (S03)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Galapagos coda dataset; zero listener or next-move claim) · **Frozen plan commit:** `3301fb9dea` · **PR:** [#4798](https://github.com/DenisSergeevitch/whales2human/pull/4798)

## Question
Across `S03` Galapagos codas (`>= 3` clicks, finite `mean_pk2`), does `mean_pk2` correlate with mean ICI (`sum(icis) / len(icis)`) across recording dates?

## Results
| Spec | Dates | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive dates |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 23 | 550 | 0.0031 | [-0.0790, 0.0839] | 0.9393 | 11/23 |
| `G1` | 22 | 542 | 0.0043 | [-0.0805, 0.0870] | 0.9224 | 11/22 |
| `G2` | 22 | 391 | -0.0228 | [-0.1188, 0.0779] | 0.6630 | 11/22 |
| `G3` | 19 | 221 | -0.0137 | [-0.1458, 0.1133] | 0.8437 | 7/19 |
| `G4` | 23 | 455 | 0.0486 | [-0.0541, 0.1487] | 0.3616 | 14/23 |

## Interpretation & Scope
- `S03` (`s03_galapagos_2023.csv`, SHA-256 `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d`) is scored across recording dates with density (`G1`), low-mismatch (`G2`), and structural (`G3`/`G4`) guards matching `plan.md` 1-for-1.
- No discovery or translation check changed. This is a within-coda spectral/timing measurement on a reused catalogue with no caller-identity or listener-response claim.

## Strongest Limitation & Next Decisive Test
- Reused `S03` codas lack individual whale identity and synchronous recipient behavioral tracks.
- Next decisive test: measure spectral-peak vs. timing structure on new individually attributed multi-tag recordings with pre-call listener baselines.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=6.939e-18).
```bash
D=$(mktemp -d)
python3 experiments/s03-pk2-vs-mean-ici/score.py --self-test
python3 experiments/s03-pk2-vs-mean-ici/score.py --data-dir "$DATA_DIR" --json-out "$D/s03-pk2-vs-mean-ici.json"
python3 experiments/s03-pk2-vs-mean-ici/check.py --data-dir "$DATA_DIR" --json-in "$D/s03-pk2-vs-mean-ici.json"
```
