# T-4724 · Vertical speed (vspeed_mean) vs. body acceleration (odba_rms) in focal pre-sonar S299R BUZZ bouts

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused tagged-whale dataset; zero listener or next-move claim) · **Frozen plan commit:** `ab0180e730` · **PR:** [#4724](https://github.com/DenisSergeevitch/whales2human/pull/4724)

## Question
In deduplicated focal (`Focal == 'TRUE'`) pre-sonar `BUZZ` rows in `S299R` (kinematics of the tagged whale during marked buzz intervals), does `vspeed_mean` correlate with `odba_rms` across deployment dates?

## Results
| Spec | Dates | Rows | Mean Spearman `rho` | 95% CI | Exact sign-flip `p` | Positive dates |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 12 | 893 | -0.0516 | [-0.2013, 0.0927] | 0.5244 | 5/12 |
| `G1` | 12 | 1074 | -0.0279 | [-0.1406, 0.0928] | 0.6626 | 5/12 |
| `G2` | 10 | 551 | -0.0539 | [-0.2291, 0.1198] | 0.5859 | 4/10 |
| `G3` | 10 | 340 | -0.1147 | [-0.2709, 0.0456] | 0.2207 | 3/10 |
| `G4` | 12 | 887 | -0.0500 | [-0.1913, 0.0883] | 0.5381 | 5/12 |

## Interpretation & Scope
- `S299R` (`s299r_supplement.csv`, SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`) is deduplicated on `(ind, sfromtot)` and cut strictly before each tag's first active sonar (`CAS`/`HPS`/`MPS`), restricting `P1` and `G2`–`G4` to `Focal == 'TRUE'` (`G1` includes all `Focal` rows as a sensitivity check).
- **Attribution caveat:** `BUZZ` rows reflect tagged-whale kinematics during marked buzz intervals; click-level caller identity inside buzzes remains open (see `#2980`).
- Deployment dates (`ind[:-1]`) are the sampling units with exact two-sided sign-flip `p`.
- No discovery or translation check changed. This is a deployment-date-level measurement (noting `sw16_134a` and `sw16_134b` share a deployment date) on a reused dataset with no listener-response claim.

## Strongest Limitation & Next Decisive Test
- Reused `S299R` contains only 12 pre-sonar deployment dates and no synchronous recipient movement tracks, so deployment-date-level correlation cannot test inter-whale communication.
- Next decisive test: test whether vocal state predicts an independently tagged nearby listener's next behavioral change after controlling for the listener's own pre-call trajectory.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=2.082e-17).
```bash
D=$(mktemp -d)
python3 experiments/s299r-focal-buzz-vspeed-vs-odba/score.py --self-test
python3 experiments/s299r-focal-buzz-vspeed-vs-odba/score.py --data-dir "$DATA_DIR" --json-out "$D/s299r-focal-buzz-vspeed-vs-odba.json"
python3 experiments/s299r-focal-buzz-vspeed-vs-odba/check.py --data-dir "$DATA_DIR" --json-in "$D/s299r-focal-buzz-vspeed-vs-odba.json"
```
