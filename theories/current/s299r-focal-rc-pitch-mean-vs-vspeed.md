# T-4787 · Mean pitch (pitch_mean) vs. mean vertical speed (vspeed_mean) in focal pre-sonar S299R RC trains

**Verdict:** `SUPPORTED` · **Stage:** Stage 3 (reused tagged-whale dataset; zero listener or next-move claim) · **Frozen plan commit:** `480aea780c` · **PR:** [#4787](https://github.com/DenisSergeevitch/whales2human/pull/4787)

## Question
In deduplicated focal (`Focal == 'TRUE'`) pre-sonar `RC` trains in `S299R`, does mean body pitch (`pitch_mean`) correlate with mean vertical speed (`vspeed_mean`) across deployment dates?

## Results
| Spec | Dates | Rows | Mean Spearman `rho` | 95% CI | Exact sign-flip `p` | Positive dates |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 12 | 3024 | -0.9379 | [-0.9626, -0.9109] | 0.0005 | 0/12 |
| `G1` | 12 | 3758 | -0.9364 | [-0.9598, -0.9099] | 0.0005 | 0/12 |
| `G2` | 10 | 1439 | -0.9438 | [-0.9728, -0.9121] | 0.0020 | 0/10 |
| `G3` | 12 | 1585 | -0.9363 | [-0.9592, -0.9090] | 0.0005 | 0/12 |
| `G4` | 12 | 2475 | -0.9581 | [-0.9748, -0.9378] | 0.0005 | 0/12 |

## Interpretation & Scope
- `S299R` (`s299r_supplement.csv`, SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`) is deduplicated on `(ind, sfromtot)` and cut strictly before each tag's first active sonar (`CAS`/`HPS`/`MPS`), restricting `P1` and `G2`–`G4` to `Focal == 'TRUE'` (`G1` includes all `Focal` rows as a sensitivity check).
- Deployment dates (`ind[:-1]`) are the sampling units with exact two-sided sign-flip `p`.
- No discovery or translation check changed. This is a deployment-date-level measurement (noting `sw16_134a` and `sw16_134b` share a deployment date) on a reused dataset with no listener-response claim.

## Strongest Limitation & Next Decisive Test
- Reused `S299R` contains only 12 pre-sonar deployment dates and no synchronous recipient movement tracks, so deployment-date-level correlation cannot test inter-whale communication.
- Next decisive test: test whether vocal state predicts an independently tagged nearby listener's next behavioral change after controlling for the listener's own pre-call trajectory.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=1.110e-16).
```bash
D=$(mktemp -d)
python3 experiments/s299r-focal-rc-pitch-mean-vs-vspeed/score.py --self-test
python3 experiments/s299r-focal-rc-pitch-mean-vs-vspeed/score.py --data-dir "$DATA_DIR" --json-out "$D/s299r-focal-rc-pitch-mean-vs-vspeed.json"
python3 experiments/s299r-focal-rc-pitch-mean-vs-vspeed/check.py --data-dir "$DATA_DIR" --json-in "$D/s299r-focal-rc-pitch-mean-vs-vspeed.json"
```
