# T-4783 · Fourth vs. third interval ratio ln(ICI4 / ICI3) in one-copy Dominica 5R1 codas (S01)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Dominica coda catalogue; zero listener or next-move claim) · **Frozen plan commit:** `50e588bdb8` · **PR:** [#4783](https://github.com/DenisSergeevitch/whales2human/pull/4783)

## Question
In one-copy `5R1` codas (`nClicks == 5`, `len(icis) == 4`, later-listed `tools/coda-pairs.csv` views dropped) in `S01`, is `ln(ICI4 / ICI3)` systematically nonzero across normalized dates and units?

## Results
| Spec | Units | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive units |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 55 | 1358 | -0.0684 | [-0.0895, -0.0464] | 0.0001 | 9/55 |
| `G1` | 26 | 1032 | -0.0629 | [-0.0871, -0.0404] | 0.0001 | 4/26 |
| `G2` | 10 | 1351 | -0.0717 | [-0.1031, -0.0431] | 0.0026 | 0/10 |
| `G3` | 46 | 1002 | -0.0671 | [-0.0902, -0.0422] | 0.0001 | 7/46 |
| `G4` | 9 | 356 | -0.0755 | [-0.1161, -0.0345] | 0.0154 | 2/9 |

## Interpretation & Scope
- `S01` (`DominicaCodas.csv`, SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`) normalizes `/` and `-` date separators to `DD/MM/YYYY`, stops at the first missing/nonpositive ICI, enforces `nClicks == len(icis) + 1`, and drops later-listed dual-tag views from `tools/coda-pairs.csv` (`table == 'DominicaCodas'`) directly in `P1`.
- `G2` computes each `(unit, date)` score separately before averaging across dates within each social unit; `G3` and `G4` split early (`<= 2014`) vs. later (`>= 2015`) field years.
- No discovery or translation check changed. This is a within-coda structural measurement on a reused catalogue with no listener-response claim.

## Strongest Limitation & Next Decisive Test
- Reused `S01` codas lack synchronous recipient movement tracks, so within-coda interval structure cannot test inter-whale behavioral prediction.
- Next decisive test: test whether interval structure predicts an independently tagged listener's next behavioral change on new multi-tag recordings.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=1.388e-17).
```bash
D=$(mktemp -d)
python3 experiments/s01-5r1-ici4-vs-ici3-ratio/score.py --self-test
python3 experiments/s01-5r1-ici4-vs-ici3-ratio/score.py --data-dir "$DATA_DIR" --json-out "$D/s01-5r1-ici4-vs-ici3-ratio.json"
python3 experiments/s01-5r1-ici4-vs-ici3-ratio/check.py --data-dir "$DATA_DIR" --json-in "$D/s01-5r1-ici4-vs-ici3-ratio.json"
```
