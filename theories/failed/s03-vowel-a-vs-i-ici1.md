# T-4750 · Opening interval (ICI1) contrast between a-vowel and i-vowel Galapagos codas (S03)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Galapagos coda dataset; zero listener or next-move claim) · **Frozen plan commit:** `a273ef0e26` · **PR:** [#4750](https://github.com/DenisSergeevitch/whales2human/pull/4750)

## Question
On `S03` Galapagos dates with `>= 3` `a`-vowel and `>= 3` `i`-vowel codas (`autovbycoda`), does mean `ICI1` differ between `a`-vowel and `i`-vowel codas?

## Results
| Spec | Dates | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive dates |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 15 | 267 | 0.0187 | [-0.0180, 0.0620] | 0.4366 | 8/15 |
| `G1` | 11 | 211 | 0.0087 | [-0.0227, 0.0334] | 0.6056 | 6/11 |
| `G2` | 15 | 267 | 0.0187 | [-0.0186, 0.0611] | 0.4382 | 8/15 |
| `G3` | 11 | 176 | 0.0016 | [-0.0338, 0.0337] | 0.9201 | 6/11 |
| `G4` | 14 | 224 | 0.0322 | [-0.0007, 0.0748] | 0.1011 | 9/14 |

## Interpretation & Scope
- `S03` (`s03_galapagos_2023.csv`, SHA-256 `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d`) is scored across recording dates with density (`G1`), low-mismatch (`G2`), and structural (`G3`/`G4`) guards matching `plan.md` 1-for-1.
- No discovery or translation check changed. This is a within-coda spectral/timing measurement on a reused catalogue with no caller-identity or listener-response claim.

## Strongest Limitation & Next Decisive Test
- Reused `S03` codas lack individual whale identity and synchronous recipient behavioral tracks.
- Next decisive test: measure spectral-peak vs. timing structure on new individually attributed multi-tag recordings with pre-call listener baselines.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=8.674e-18).
```bash
D=$(mktemp -d)
python3 experiments/s03-vowel-a-vs-i-ici1/score.py --self-test
python3 experiments/s03-vowel-a-vs-i-ici1/score.py --data-dir "$DATA_DIR" --json-out "$D/s03-vowel-a-vs-i-ici1.json"
python3 experiments/s03-vowel-a-vs-i-ici1/check.py --data-dir "$DATA_DIR" --json-in "$D/s03-vowel-a-vs-i-ici1.json"
```
