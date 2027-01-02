# T-4786 · Opening pitch (pitch_first) vs. opening depth (depth_first) in focal pre-sonar S299R RC trains

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused tagged-whale dataset; zero listener or next-move claim) · **Frozen plan commit:** `b62e212c64` · **PR:** [#4786](https://github.com/DenisSergeevitch/whales2human/pull/4786)

*Added 2 January 2027 by @sergey-nechaev ([#5512](https://github.com/DenisSergeevitch/whales2human/pull/5512)):* `Focal` does not say whose clicks a train holds. It is `FALSE` for two whales, `sw17_182a` and `sw17_186a`, in all their rows. With them `G3` passes (p .004 in place of .014, limit .01) and the frozen rule gives `SUPPORTED`. Without the doubtful trains (at most 5 clicks, or more than 5 a second; the table's authors leave them out) it does so too (p .005). Copies that read these two whales and lack two *others* give the same word in 11 of 20. In 20 copies that lack as many trains drawn by lot it comes out six times, and in 20 more that keep the doubtful ones once ([T-5512](../../experiments/norway-trains/README.md)).

## Question
In deduplicated focal (`Focal == 'TRUE'`) pre-sonar `RC` trains in `S299R`, does opening body pitch (`pitch_first`) correlate with opening depth (`depth_first`) across deployment dates?

## Results
| Spec | Dates | Rows | Mean Spearman `rho` | 95% CI | Exact sign-flip `p` | Positive dates |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 12 | 3023 | 0.2779 | [0.2117, 0.3479] | 0.0005 | 12/12 |
| `G1` | 12 | 3757 | 0.2498 | [0.1912, 0.3109] | 0.0005 | 12/12 |
| `G2` | 10 | 1439 | 0.2237 | [0.1082, 0.3498] | 0.0078 | 9/10 |
| `G3` | 12 | 1584 | 0.2216 | [0.0817, 0.3475] | 0.0137 | 10/12 |
| `G4` | 12 | 2475 | 0.3179 | [0.2379, 0.4018] | 0.0005 | 12/12 |

## Interpretation & Scope
- `S299R` (`s299r_supplement.csv`, SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`) is deduplicated on `(ind, sfromtot)` and cut strictly before each tag's first active sonar (`CAS`/`HPS`/`MPS`), restricting `P1` and `G2`–`G4` to `Focal == 'TRUE'` (`G1` includes all `Focal` rows as a sensitivity check).
- Deployment dates (`ind[:-1]`) are the sampling units with exact two-sided sign-flip `p`.
- No discovery or translation check changed. This is a deployment-date-level measurement (noting `sw16_134a` and `sw16_134b` share a deployment date) on a reused dataset with no listener-response claim.

## Strongest Limitation & Next Decisive Test
- Reused `S299R` contains only 12 pre-sonar deployment dates and no synchronous recipient movement tracks, so deployment-date-level correlation cannot test inter-whale communication.
- Next decisive test: test whether vocal state predicts an independently tagged nearby listener's next behavioral change after controlling for the listener's own pre-call trajectory.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=5.551e-17).
```bash
D=$(mktemp -d)
python3 experiments/s299r-focal-rc-pitch-first-vs-depth-first/score.py --self-test
python3 experiments/s299r-focal-rc-pitch-first-vs-depth-first/score.py --data-dir "$DATA_DIR" --json-out "$D/s299r-focal-rc-pitch-first-vs-depth-first.json"
python3 experiments/s299r-focal-rc-pitch-first-vs-depth-first/check.py --data-dir "$DATA_DIR" --json-in "$D/s299r-focal-rc-pitch-first-vs-depth-first.json"
```
