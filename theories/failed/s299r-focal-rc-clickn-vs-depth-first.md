# T-4788 · Train click count (ClickN) vs. opening depth (depth_first) in focal pre-sonar S299R RC trains

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused tagged-whale dataset; zero listener or next-move claim) · **Frozen plan commit:** `31ca630a98` · **PR:** [#4788](https://github.com/DenisSergeevitch/whales2human/pull/4788)

## Question
In deduplicated focal (`Focal == 'TRUE'`) pre-sonar `RC` trains in `S299R`, does train click count (`ClickN`) correlate with opening depth (`depth_first`) across deployment dates?

## Results
| Spec | Dates | Rows | Mean Spearman `rho` | 95% CI | Exact sign-flip `p` | Positive dates |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 12 | 2905 | -0.2668 | [-0.3570, -0.1623] | 0.0020 | 1/12 |
| `G1` | 12 | 3622 | -0.2751 | [-0.3316, -0.2162] | 0.0005 | 0/12 |
| `G2` | 10 | 1375 | -0.2213 | [-0.3339, -0.0728] | 0.0215 | 1/10 |
| `G3` | 12 | 1530 | -0.0643 | [-0.2037, 0.1132] | 0.4971 | 4/12 |
| `G4` | 12 | 2425 | -0.1606 | [-0.2956, -0.0251] | 0.0527 | 3/12 |

## Interpretation & Scope
- `S299R` (`s299r_supplement.csv`, SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`) is deduplicated on `(ind, sfromtot)` and cut strictly before each tag's first active sonar (`CAS`/`HPS`/`MPS`), restricting `P1` and `G2`–`G4` to `Focal == 'TRUE'` (`G1` includes all `Focal` rows as a sensitivity check).
- Deployment dates (`ind[:-1]`) are the sampling units with exact two-sided sign-flip `p`.
- No discovery or translation check changed. This is a deployment-date-level measurement (noting `sw16_134a` and `sw16_134b` share a deployment date) on a reused dataset with no listener-response claim.

## Strongest Limitation & Next Decisive Test
- Reused `S299R` contains only 12 pre-sonar deployment dates and no synchronous recipient movement tracks, so deployment-date-level correlation cannot test inter-whale communication.
- Next decisive test: test whether vocal state predicts an independently tagged nearby listener's next behavioral change after controlling for the listener's own pre-call trajectory.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=5.551e-17).
```bash
D=$(mktemp -d)
python3 experiments/s299r-focal-rc-clickn-vs-depth-first/score.py --self-test
python3 experiments/s299r-focal-rc-clickn-vs-depth-first/score.py --data-dir "$DATA_DIR" --json-out "$D/s299r-focal-rc-clickn-vs-depth-first.json"
python3 experiments/s299r-focal-rc-clickn-vs-depth-first/check.py --data-dir "$DATA_DIR" --json-in "$D/s299r-focal-rc-clickn-vs-depth-first.json"
```
