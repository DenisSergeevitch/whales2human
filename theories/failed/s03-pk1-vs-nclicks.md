# T-4799 · First spectral peak (mean_pk1) vs. click count in Galapagos codas (S03)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Galapagos coda dataset; zero listener or next-move claim) · **Frozen plan commit:** `fb40c02e07` · **PR:** [#4799](https://github.com/DenisSergeevitch/whales2human/pull/4799)

## Question
Across `S03` Galapagos codas (`>= 3` clicks, finite `mean_pk1`), does `mean_pk1` correlate with click count across recording dates?

## Results
| Spec | Dates | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive dates |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 23 | 685 | -0.0058 | [-0.1126, 0.1017] | 0.9165 | 11/23 |
| `G1` | 22 | 677 | 0.0149 | [-0.0879, 0.1219] | 0.7867 | 11/22 |
| `G2` | 22 | 526 | 0.0278 | [-0.0683, 0.1269] | 0.5791 | 9/22 |
| `G3` | 22 | 367 | 0.0670 | [-0.0422, 0.1798] | 0.2419 | 14/22 |
| `G4` | 23 | 563 | -0.0551 | [-0.1853, 0.0612] | 0.4132 | 10/23 |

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
python3 experiments/s03-pk1-vs-nclicks/score.py --self-test
python3 experiments/s03-pk1-vs-nclicks/score.py --data-dir "$DATA_DIR" --json-out "$D/s03-pk1-vs-nclicks.json"
python3 experiments/s03-pk1-vs-nclicks/check.py --data-dir "$DATA_DIR" --json-in "$D/s03-pk1-vs-nclicks.json"
```
