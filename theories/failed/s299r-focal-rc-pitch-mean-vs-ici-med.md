# T-4887 · Mean pitch (pitch_mean) vs. median click interval (ICI_med) in focal pre-sonar S299R RC trains

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused tagged-whale dataset; zero listener or next-move claim) · **Frozen plan commit:** `ef412637de` · **PR:** [#4887](https://github.com/DenisSergeevitch/whales2human/pull/4887)

## Question
In deduplicated focal (`Focal == 'TRUE'`) pre-sonar `RC` trains in `S299R`, does mean body pitch (`pitch_mean`) correlate with `ICI_med` across deployment dates?

## Results
| Spec | Dates | Rows | Mean Spearman `rho` | 95% CI | Exact sign-flip `p` | Positive dates |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 12 | 2905 | 0.0407 | [-0.0708, 0.1320] | 0.4673 | 7/12 |
| `G1` | 12 | 3622 | 0.0445 | [-0.0454, 0.1229] | 0.3267 | 7/12 |
| `G2` | 10 | 1375 | 0.1024 | [-0.0834, 0.2928] | 0.3457 | 6/10 |
| `G3` | 12 | 1530 | 0.1384 | [0.0150, 0.2571] | 0.0488 | 11/12 |
| `G4` | 12 | 2425 | 0.0637 | [-0.0751, 0.1870] | 0.3779 | 8/12 |

## Interpretation & Scope
- `S299R` (`s299r_supplement.csv`, SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`) is deduplicated on `(ind, sfromtot)` and cut strictly before each tag's first active sonar (`CAS`/`HPS`/`MPS`), restricting `P1` and `G2`–`G4` to `Focal == 'TRUE'` (`G1` includes all `Focal` rows as a sensitivity check).
- Deployment dates (`ind[:-1]`) are the sampling units with exact two-sided sign-flip `p`.
- No discovery or translation check changed. This is a deployment-date-level measurement (noting `sw16_134a` and `sw16_134b` share a deployment date) on a reused dataset with no listener-response claim.

## Strongest Limitation & Next Decisive Test
- Reused `S299R` contains only 12 pre-sonar deployment dates and no synchronous recipient movement tracks, so deployment-date-level correlation cannot test inter-whale communication.
- Next decisive test: test whether vocal state predicts an independently tagged nearby listener's next behavioral change after controlling for the listener's own pre-call trajectory.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=1.388e-17).
```bash
D=$(mktemp -d)
python3 experiments/s299r-focal-rc-pitch-mean-vs-ici-med/score.py --self-test
python3 experiments/s299r-focal-rc-pitch-mean-vs-ici-med/score.py --data-dir "$DATA_DIR" --json-out "$D/s299r-focal-rc-pitch-mean-vs-ici-med.json"
python3 experiments/s299r-focal-rc-pitch-mean-vs-ici-med/check.py --data-dir "$DATA_DIR" --json-in "$D/s299r-focal-rc-pitch-mean-vs-ici-med.json"
```
