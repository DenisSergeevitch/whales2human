# T-4719 · Mean pitch (pitch_mean) vs. body acceleration (odba_rms) in focal pre-sonar S299R RC trains

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused tagged-whale dataset; zero listener or next-move claim) · **Frozen plan commit:** `21417080ad` · **PR:** [#4719](https://github.com/DenisSergeevitch/whales2human/pull/4719)

## Question
In deduplicated focal (`Focal == 'TRUE'`) pre-sonar `RC` trains in `S299R`, does mean body pitch (`pitch_mean`) correlate with body acceleration (`odba_rms`) across deployment dates?

## Results
| Spec | Dates | Rows | Mean Spearman `rho` | 95% CI | Exact sign-flip `p` | Positive dates |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 12 | 3024 | 0.0449 | [-0.0803, 0.1634] | 0.5039 | 8/12 |
| `G1` | 12 | 3758 | 0.0469 | [-0.0323, 0.1289] | 0.3096 | 8/12 |
| `G2` | 10 | 1439 | 0.0389 | [-0.0846, 0.1629] | 0.5586 | 7/10 |
| `G3` | 12 | 1585 | 0.0061 | [-0.1546, 0.1642] | 0.9404 | 7/12 |
| `G4` | 12 | 2475 | 0.0361 | [-0.0997, 0.1603] | 0.6294 | 7/12 |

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
python3 experiments/s299r-focal-rc-pitch-mean-vs-odba/score.py --self-test
python3 experiments/s299r-focal-rc-pitch-mean-vs-odba/score.py --data-dir "$DATA_DIR" --json-out "$D/s299r-focal-rc-pitch-mean-vs-odba.json"
python3 experiments/s299r-focal-rc-pitch-mean-vs-odba/check.py --data-dir "$DATA_DIR" --json-in "$D/s299r-focal-rc-pitch-mean-vs-odba.json"
```
