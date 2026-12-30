# T-4889 · Train click count (ClickN) vs. body acceleration (odba_rms) in focal pre-sonar S299R RC trains

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused tagged-whale dataset; zero listener or next-move claim) · **Frozen plan commit:** `18cc05b67b` · **PR:** [#4889](https://github.com/DenisSergeevitch/whales2human/pull/4889)

## Question
In deduplicated focal (`Focal == 'TRUE'`) pre-sonar `RC` trains in `S299R`, does train click count (`ClickN`) correlate with `odba_rms` across deployment dates?

## Results
| Spec | Dates | Rows | Mean Spearman `rho` | 95% CI | Exact sign-flip `p` | Positive dates |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 12 | 2905 | -0.2259 | [-0.3095, -0.1405] | 0.0010 | 1/12 |
| `G1` | 12 | 3622 | -0.2448 | [-0.3354, -0.1539] | 0.0010 | 1/12 |
| `G2` | 10 | 1375 | -0.0405 | [-0.1594, 0.0806] | 0.5371 | 4/10 |
| `G3` | 12 | 1530 | -0.1206 | [-0.2630, 0.0495] | 0.1738 | 2/12 |
| `G4` | 12 | 2425 | -0.0946 | [-0.2122, 0.0464] | 0.2031 | 2/12 |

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
python3 experiments/s299r-focal-rc-clickn-vs-odba/score.py --self-test
python3 experiments/s299r-focal-rc-clickn-vs-odba/score.py --data-dir "$DATA_DIR" --json-out "$D/s299r-focal-rc-clickn-vs-odba.json"
python3 experiments/s299r-focal-rc-clickn-vs-odba/check.py --data-dir "$DATA_DIR" --json-in "$D/s299r-focal-rc-clickn-vs-odba.json"
```
