# T-4860 · Body acceleration (odba_rms) vs. duration in focal pre-sonar S299R BUZZ bouts

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused tagged-whale dataset; zero listener or next-move claim) · **Frozen plan commit:** `679af5d93a` · **PR:** [#4860](https://github.com/DenisSergeevitch/whales2human/pull/4860)

## Question
In deduplicated focal (`Focal == 'TRUE'`) pre-sonar `BUZZ` rows in `S299R` (tagged-whale kinematics during marked buzz intervals), does `odba_rms` correlate with `duration` across deployment dates?

## Results
| Spec | Dates | Rows | Mean Spearman `rho` | 95% CI | Exact sign-flip `p` | Positive dates |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 12 | 893 | 0.2070 | [0.0861, 0.3379] | 0.0088 | 9/12 |
| `G1` | 12 | 1074 | 0.2183 | [0.1018, 0.3449] | 0.0054 | 10/12 |
| `G2` | 10 | 551 | 0.0825 | [-0.1159, 0.2916] | 0.4648 | 5/10 |
| `G3` | 10 | 340 | 0.2070 | [0.1134, 0.2872] | 0.0059 | 9/10 |
| `G4` | 12 | 887 | 0.2070 | [0.0870, 0.3388] | 0.0093 | 9/12 |

## Interpretation & Scope
- `S299R` (`s299r_supplement.csv`, SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`) is deduplicated on `(ind, sfromtot)` and cut strictly before each tag's first active sonar (`CAS`/`HPS`/`MPS`), restricting `P1` and `G2`–`G4` to `Focal == 'TRUE'` (`G1` includes all `Focal` rows as a sensitivity check).
- **Attribution caveat:** `BUZZ` rows reflect tagged-whale kinematics during marked buzz intervals; click-level caller identity inside buzzes remains open (see `#2980`).
- Deployment dates (`ind[:-1]`) are the sampling units with exact two-sided sign-flip `p`.
- No discovery or translation check changed. This is a deployment-date-level measurement (noting `sw16_134a` and `sw16_134b` share a deployment date) on a reused dataset with no listener-response claim.

## Strongest Limitation & Next Decisive Test
- Reused `S299R` contains only 12 pre-sonar deployment dates and no synchronous recipient movement tracks, so deployment-date-level correlation cannot test inter-whale communication.
- Next decisive test: test whether vocal state predicts an independently tagged nearby listener's next behavioral change after controlling for the listener's own pre-call trajectory.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=5.551e-17).
```bash
D=$(mktemp -d)
python3 experiments/s299r-focal-buzz-odba-vs-duration/score.py --self-test
python3 experiments/s299r-focal-buzz-odba-vs-duration/score.py --data-dir "$DATA_DIR" --json-out "$D/s299r-focal-buzz-odba-vs-duration.json"
python3 experiments/s299r-focal-buzz-odba-vs-duration/check.py --data-dir "$DATA_DIR" --json-in "$D/s299r-focal-buzz-odba-vs-duration.json"
```
