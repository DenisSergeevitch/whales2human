# T-4800 · Spectral peak separation (mean_pk2 - mean_pk1) vs. mean ICI in Galapagos codas (S03)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Galapagos coda dataset; zero listener or next-move claim) · **Frozen plan commit:** `a48a099740` · **PR:** [#4800](https://github.com/DenisSergeevitch/whales2human/pull/4800)

## Question
Across `S03` Galapagos codas (`>= 3` clicks, finite `mean_pk1` and `mean_pk2`), does peak separation (`mean_pk2 - mean_pk1`) correlate with mean ICI across recording dates?

## Results
| Spec | Dates | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive dates |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 23 | 550 | 0.0412 | [-0.0380, 0.1186] | 0.3229 | 14/23 |
| `G1` | 22 | 542 | 0.0561 | [-0.0192, 0.1334] | 0.1692 | 14/22 |
| `G2` | 22 | 391 | 0.0209 | [-0.0797, 0.1232] | 0.6892 | 12/22 |
| `G3` | 19 | 221 | 0.0943 | [0.0133, 0.1792] | 0.0492 | 13/19 |
| `G4` | 23 | 455 | 0.0987 | [0.0052, 0.1919] | 0.0542 | 15/23 |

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
python3 experiments/s03-pk-spread-vs-mean-ici/score.py --self-test
python3 experiments/s03-pk-spread-vs-mean-ici/score.py --data-dir "$DATA_DIR" --json-out "$D/s03-pk-spread-vs-mean-ici.json"
python3 experiments/s03-pk-spread-vs-mean-ici/check.py --data-dir "$DATA_DIR" --json-in "$D/s03-pk-spread-vs-mean-ici.json"
```
