# T-4718 · Opening pitch (pitch_first) vs. median click interval (ICI_med) in focal pre-sonar S299R RC trains

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused tagged-whale dataset; zero listener or next-move claim) · **Frozen plan commit:** `6cc288ae37` · **PR:** [#4718](https://github.com/DenisSergeevitch/whales2human/pull/4718)

## Question
In deduplicated focal (`Focal == 'TRUE'`) pre-sonar `RC` trains in `S299R`, does opening body pitch (`pitch_first`) correlate with median inter-click interval (`ICI_med`) across deployment dates?

## Results
| Spec | Dates | Rows | Mean Spearman `rho` | 95% CI | Exact sign-flip `p` | Positive dates |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 12 | 2905 | 0.0058 | [-0.0823, 0.0801] | 0.9077 | 6/12 |
| `G1` | 12 | 3622 | 0.0092 | [-0.0623, 0.0763] | 0.8081 | 5/12 |
| `G2` | 10 | 1375 | 0.0750 | [-0.0818, 0.2473] | 0.4375 | 6/10 |
| `G3` | 12 | 1530 | 0.1234 | [0.0365, 0.2443] | 0.0127 | 10/12 |
| `G4` | 12 | 2425 | 0.0349 | [-0.0778, 0.1388] | 0.5610 | 7/12 |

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
python3 experiments/s299r-focal-rc-pitch-first-vs-ici-med/score.py --self-test
python3 experiments/s299r-focal-rc-pitch-first-vs-ici-med/score.py --data-dir "$DATA_DIR" --json-out "$D/s299r-focal-rc-pitch-first-vs-ici-med.json"
python3 experiments/s299r-focal-rc-pitch-first-vs-ici-med/check.py --data-dir "$DATA_DIR" --json-in "$D/s299r-focal-rc-pitch-first-vs-ici-med.json"
```
