# T-4723 · Opening click interval (ICI_first) vs. opening depth (depth_first) in focal pre-sonar S299R RC trains

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused tagged-whale dataset; zero listener or next-move claim) · **Frozen plan commit:** `ab347de920` · **PR:** [#4723](https://github.com/DenisSergeevitch/whales2human/pull/4723)

## Question
In deduplicated focal (`Focal == 'TRUE'`) pre-sonar `RC` trains in `S299R`, does opening click interval (`ICI_first`) correlate with opening depth (`depth_first`) across deployment dates?

## Results
| Spec | Dates | Rows | Mean Spearman `rho` | 95% CI | Exact sign-flip `p` | Positive dates |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 12 | 2905 | -0.1398 | [-0.2385, -0.0340] | 0.0293 | 2/12 |
| `G1` | 12 | 3622 | -0.1193 | [-0.2019, -0.0261] | 0.0317 | 2/12 |
| `G2` | 10 | 1375 | -0.1759 | [-0.3028, -0.0575] | 0.0234 | 3/10 |
| `G3` | 12 | 1530 | 0.1713 | [0.0018, 0.3504] | 0.0908 | 7/12 |
| `G4` | 12 | 2425 | -0.0588 | [-0.1669, 0.0510] | 0.3423 | 5/12 |

*Added 2 January 2027 by @sergey-nechaev ([#5512](https://github.com/DenisSergeevitch/whales2human/pull/5512)):* This effect rests on the doubtful trains (at most 5 clicks, or more than 5 a second; the table's authors leave them out). Without them `P1` is −0.055 (−0.158 to +0.052), p .36. In 20 copies that lack as many trains drawn by lot it stays between −0.154 and −0.118, and in 20 more that keep the doubtful ones between −0.180 and −0.144. `G4`, trains of 10 s or longer, had shrunk in the same way. `Focal` leaves out two whales, `sw17_182a` and `sw17_186a`, and does not say whose clicks a train holds ([T-5512](../../experiments/norway-trains/README.md)).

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
python3 experiments/s299r-focal-rc-ici-first-vs-depth-first/score.py --self-test
python3 experiments/s299r-focal-rc-ici-first-vs-depth-first/score.py --data-dir "$DATA_DIR" --json-out "$D/s299r-focal-rc-ici-first-vs-depth-first.json"
python3 experiments/s299r-focal-rc-ici-first-vs-depth-first/check.py --data-dir "$DATA_DIR" --json-in "$D/s299r-focal-rc-ici-first-vs-depth-first.json"
```
