# T-4722 · Following pause duration (pausedur) vs. click count (ClickN) in focal pre-sonar S299R RC trains

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused tagged-whale dataset; zero listener or next-move claim) · **Frozen plan commit:** `f42d7416ad` · **PR:** [#4722](https://github.com/DenisSergeevitch/whales2human/pull/4722)

## Question
In deduplicated focal (`Focal == 'TRUE'`) pre-sonar `RC` trains with positive `pausedur` in `S299R`, does following pause duration (`pausedur`) correlate with train click count (`ClickN`) across deployment dates?

## Results
| Spec | Dates | Rows | Mean Spearman `rho` | 95% CI | Exact sign-flip `p` | Positive dates |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 12 | 2144 | 0.2767 | [0.1946, 0.3550] | 0.0005 | 12/12 |
| `G1` | 12 | 2721 | 0.2512 | [0.1721, 0.3270] | 0.0005 | 12/12 |
| `G2` | 10 | 875 | 0.2564 | [0.1150, 0.4088] | 0.0117 | 8/10 |
| `G3` | 12 | 1193 | 0.1795 | [0.0897, 0.2608] | 0.0039 | 11/12 |
| `G4` | 12 | 1750 | 0.1411 | [0.0499, 0.2330] | 0.0161 | 10/12 |

## Interpretation & Scope
- `S299R` (`s299r_supplement.csv`, SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`) is deduplicated on `(ind, sfromtot)` and cut strictly before each tag's first active sonar (`CAS`/`HPS`/`MPS`), restricting `P1` and `G2`–`G4` to `Focal == 'TRUE'` (`G1` includes all `Focal` rows as a sensitivity check).
- Deployment dates (`ind[:-1]`) are the sampling units with exact two-sided sign-flip `p`.
- No discovery or translation check changed. This is a deployment-date-level acoustic-annotation measurement (both `pausedur` and `ClickN` are acoustic annotations, and `sw16_134a`/`sw16_134b` share a deployment date) on a reused dataset with no listener-response claim.

## Strongest Limitation & Next Decisive Test
- Reused `S299R` contains only 12 pre-sonar deployment dates and no synchronous recipient movement tracks, so deployment-date-level correlation cannot test inter-whale communication.
- Next decisive test: test whether vocal state predicts an independently tagged nearby listener's next behavioral change after controlling for the listener's own pre-call trajectory.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=5.551e-17).
```bash
D=$(mktemp -d)
python3 experiments/s299r-focal-rc-pausedur-vs-clickn/score.py --self-test
python3 experiments/s299r-focal-rc-pausedur-vs-clickn/score.py --data-dir "$DATA_DIR" --json-out "$D/s299r-focal-rc-pausedur-vs-clickn.json"
python3 experiments/s299r-focal-rc-pausedur-vs-clickn/check.py --data-dir "$DATA_DIR" --json-in "$D/s299r-focal-rc-pausedur-vs-clickn.json"
```
