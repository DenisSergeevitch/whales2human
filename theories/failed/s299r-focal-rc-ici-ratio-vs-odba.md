# T-4858 · Opening-to-median ICI ratio ln(ICI_first / ICI_med) vs. odba_rms in focal pre-sonar S299R RC trains

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused tagged-whale dataset; zero listener or next-move claim) · **Frozen plan commit:** `8924189a88` · **PR:** [#4858](https://github.com/DenisSergeevitch/whales2human/pull/4858)

## Question
In deduplicated focal (`Focal == 'TRUE'`) pre-sonar `RC` trains in `S299R`, does scale-invariant `ln(ICI_first / ICI_med)` correlate with `odba_rms` across deployment dates?

## Results
| Spec | Dates | Rows | Mean Spearman `rho` | 95% CI | Exact sign-flip `p` | Positive dates |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 12 | 2905 | -0.0040 | [-0.0710, 0.0735] | 0.9214 | 6/12 |
| `G1` | 12 | 3622 | 0.0290 | [-0.0518, 0.1144] | 0.5352 | 7/12 |
| `G2` | 10 | 1375 | 0.0052 | [-0.0696, 0.0863] | 0.9062 | 6/10 |
| `G3` | 12 | 1530 | -0.0377 | [-0.1207, 0.0507] | 0.4233 | 4/12 |
| `G4` | 12 | 2425 | 0.0847 | [-0.0078, 0.1913] | 0.1509 | 8/12 |

## Interpretation & Scope
- `S299R` (`s299r_supplement.csv`, SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`) is deduplicated on `(ind, sfromtot)` and cut strictly before each tag's first active sonar (`CAS`/`HPS`/`MPS`), restricting `P1` and `G2`–`G4` to `Focal == 'TRUE'` (`G1` includes all `Focal` rows as a sensitivity check).
- Deployment dates (`ind[:-1]`) are the sampling units with exact two-sided sign-flip `p`.
- No discovery or translation check changed. This is a deployment-date-level measurement (noting `sw16_134a` and `sw16_134b` share a deployment date) on a reused dataset with no listener-response claim.

## Strongest Limitation & Next Decisive Test
- Reused `S299R` contains only 12 pre-sonar deployment dates and no synchronous recipient movement tracks, so deployment-date-level correlation cannot test inter-whale communication.
- Next decisive test: test whether vocal state predicts an independently tagged nearby listener's next behavioral change after controlling for the listener's own pre-call trajectory.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=1.735e-17).
```bash
D=$(mktemp -d)
python3 experiments/s299r-focal-rc-ici-ratio-vs-odba/score.py --self-test
python3 experiments/s299r-focal-rc-ici-ratio-vs-odba/score.py --data-dir "$DATA_DIR" --json-out "$D/s299r-focal-rc-ici-ratio-vs-odba.json"
python3 experiments/s299r-focal-rc-ici-ratio-vs-odba/check.py --data-dir "$DATA_DIR" --json-in "$D/s299r-focal-rc-ici-ratio-vs-odba.json"
```
