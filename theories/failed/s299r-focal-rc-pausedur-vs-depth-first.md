# T-4859 · Following pause duration (pausedur) vs. opening depth (depth_first) in focal pre-sonar S299R RC trains

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused tagged-whale dataset; zero listener or next-move claim) · **Frozen plan commit:** `732491b763` · **PR:** [#4859](https://github.com/DenisSergeevitch/whales2human/pull/4859)

## Question
In deduplicated focal (`Focal == 'TRUE'`) pre-sonar `RC` trains with positive `pausedur` in `S299R`, does `pausedur` correlate with `depth_first` across deployment dates?

## Results
| Spec | Dates | Rows | Mean Spearman `rho` | 95% CI | Exact sign-flip `p` | Positive dates |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 12 | 2161 | -0.1678 | [-0.2770, -0.0540] | 0.0200 | 2/12 |
| `G1` | 12 | 2731 | -0.1574 | [-0.2369, -0.0756] | 0.0063 | 2/12 |
| `G2` | 10 | 917 | -0.0203 | [-0.1804, 0.1627] | 0.8340 | 5/10 |
| `G3` | 12 | 1244 | 0.0131 | [-0.0973, 0.1168] | 0.8320 | 7/12 |
| `G4` | 12 | 1783 | -0.1014 | [-0.2353, 0.0425] | 0.1929 | 4/12 |

*Added 2 January 2027 by @sergey-nechaev ([#5512](https://github.com/DenisSergeevitch/whales2human/pull/5512)):* This effect rests on the doubtful trains (at most 5 clicks, or more than 5 a second; the table's authors leave them out). Without them `P1` is −0.080 (−0.242 to +0.087), p .37. In 20 copies that lack as many trains drawn by lot it stays between −0.186 and −0.139, and in 20 more that keep the doubtful ones between −0.211 and −0.168. `G4`, trains of 10 s or longer, had shrunk in the same way. `Focal` leaves out two whales, `sw17_182a` and `sw17_186a`, and does not say whose clicks a train holds. With them `P1` has p .006 and passes the limit of .01, as in 8 of 20 copies that read these two and lack two *others* ([T-5512](../../experiments/norway-trains/README.md)).

## Interpretation & Scope
- `S299R` (`s299r_supplement.csv`, SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`) is deduplicated on `(ind, sfromtot)` and cut strictly before each tag's first active sonar (`CAS`/`HPS`/`MPS`), restricting `P1` and `G2`–`G4` to `Focal == 'TRUE'` (`G1` includes all `Focal` rows as a sensitivity check).
- Deployment dates (`ind[:-1]`) are the sampling units with exact two-sided sign-flip `p`.
- No discovery or translation check changed. This is a deployment-date-level measurement (noting `sw16_134a` and `sw16_134b` share a deployment date) on a reused dataset with no listener-response claim.

## Strongest Limitation & Next Decisive Test
- Reused `S299R` contains only 12 pre-sonar deployment dates and no synchronous recipient movement tracks, so deployment-date-level correlation cannot test inter-whale communication.
- Next decisive test: test whether vocal state predicts an independently tagged nearby listener's next behavioral change after controlling for the listener's own pre-call trajectory.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=3.469e-18).
```bash
D=$(mktemp -d)
python3 experiments/s299r-focal-rc-pausedur-vs-depth-first/score.py --self-test
python3 experiments/s299r-focal-rc-pausedur-vs-depth-first/score.py --data-dir "$DATA_DIR" --json-out "$D/s299r-focal-rc-pausedur-vs-depth-first.json"
python3 experiments/s299r-focal-rc-pausedur-vs-depth-first/check.py --data-dir "$DATA_DIR" --json-in "$D/s299r-focal-rc-pausedur-vs-depth-first.json"
```
