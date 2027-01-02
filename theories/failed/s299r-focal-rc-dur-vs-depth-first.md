# T-4856 · Train duration vs. opening depth (depth_first) in focal pre-sonar S299R RC trains

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused tagged-whale dataset; zero listener or next-move claim) · **Frozen plan commit:** `ee3538eafc` · **PR:** [#4856](https://github.com/DenisSergeevitch/whales2human/pull/4856)

## Question
In deduplicated focal (`Focal == 'TRUE'`) pre-sonar `RC` trains in `S299R`, does train duration (`duration`) correlate with opening depth (`depth_first`) across deployment dates?

## Results
| Spec | Dates | Rows | Mean Spearman `rho` | 95% CI | Exact sign-flip `p` | Positive dates |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 12 | 3023 | -0.3560 | [-0.4701, -0.2324] | 0.0010 | 1/12 |
| `G1` | 12 | 3757 | -0.3666 | [-0.4455, -0.2825] | 0.0005 | 0/12 |
| `G2` | 10 | 1439 | -0.2671 | [-0.3900, -0.1288] | 0.0098 | 1/10 |
| `G3` | 12 | 1584 | -0.0598 | [-0.2542, 0.1508] | 0.5884 | 5/12 |
| `G4` | 12 | 2475 | -0.3344 | [-0.4680, -0.1931] | 0.0024 | 1/12 |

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
python3 experiments/s299r-focal-rc-dur-vs-depth-first/score.py --self-test
python3 experiments/s299r-focal-rc-dur-vs-depth-first/score.py --data-dir "$DATA_DIR" --json-out "$D/s299r-focal-rc-dur-vs-depth-first.json"
python3 experiments/s299r-focal-rc-dur-vs-depth-first/check.py --data-dir "$DATA_DIR" --json-in "$D/s299r-focal-rc-dur-vs-depth-first.json"
```
