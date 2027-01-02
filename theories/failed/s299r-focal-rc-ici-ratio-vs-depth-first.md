# T-4789 · Opening-to-median ICI ratio ln(ICI_first / ICI_med) vs. opening depth in focal pre-sonar S299R RC trains

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused tagged-whale dataset; zero listener or next-move claim) · **Frozen plan commit:** `8c30b72b22` · **PR:** [#4789](https://github.com/DenisSergeevitch/whales2human/pull/4789)

## Question
In deduplicated focal (`Focal == 'TRUE'`) pre-sonar `RC` trains in `S299R`, does scale-invariant `ln(ICI_first / ICI_med)` correlate with opening depth (`depth_first`) across deployment dates?

## Results
| Spec | Dates | Rows | Mean Spearman `rho` | 95% CI | Exact sign-flip `p` | Positive dates |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 12 | 2905 | 0.1586 | [0.1006, 0.2248] | 0.0010 | 11/12 |
| `G1` | 12 | 3622 | 0.1718 | [0.1158, 0.2353] | 0.0010 | 11/12 |
| `G2` | 10 | 1375 | -0.0894 | [-0.1987, 0.0123] | 0.1406 | 4/10 |
| `G3` | 12 | 1530 | 0.2580 | [0.1641, 0.3660] | 0.0010 | 11/12 |
| `G4` | 12 | 2425 | 0.2437 | [0.1666, 0.3401] | 0.0005 | 12/12 |

## Interpretation & Scope
- `S299R` (`s299r_supplement.csv`, SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`) is deduplicated on `(ind, sfromtot)` and cut strictly before each tag's first active sonar (`CAS`/`HPS`/`MPS`), restricting `P1` and `G2`–`G4` to `Focal == 'TRUE'` (`G1` includes all `Focal` rows as a sensitivity check).
- Deployment dates (`ind[:-1]`) are the sampling units with exact two-sided sign-flip `p`.
- No discovery or translation check changed. This is a deployment-date-level measurement (noting `sw16_134a` and `sw16_134b` share a deployment date) on a reused dataset with no listener-response claim.

## Strongest Limitation & Next Decisive Test
- Reused `S299R` contains only 12 pre-sonar deployment dates and no synchronous recipient movement tracks, so deployment-date-level correlation cannot test inter-whale communication.
- Next decisive test: test whether vocal state predicts an independently tagged nearby listener's next behavioral change after controlling for the listener's own pre-call trajectory.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=2.776e-17).
```bash
D=$(mktemp -d)
python3 experiments/s299r-focal-rc-ici-ratio-vs-depth-first/score.py --self-test
python3 experiments/s299r-focal-rc-ici-ratio-vs-depth-first/score.py --data-dir "$DATA_DIR" --json-out "$D/s299r-focal-rc-ici-ratio-vs-depth-first.json"
python3 experiments/s299r-focal-rc-ici-ratio-vs-depth-first/check.py --data-dir "$DATA_DIR" --json-in "$D/s299r-focal-rc-ici-ratio-vs-depth-first.json"
```
