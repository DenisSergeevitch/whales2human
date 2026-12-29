# T-4826 · Closing vs. opening interval ratio ln(ICI4 / ICI1) in one-copy Dominica 5R1 codas (S01)

**Verdict:** `SUPPORTED` · **Stage:** Stage 3 (reused Dominica coda catalogue; zero listener or next-move claim) · **Frozen plan commit:** `06ab2cfa47` · **PR:** [#4826](https://github.com/DenisSergeevitch/whales2human/pull/4826)

## Question
In one-copy `5R1` codas (`nClicks == 5`, `len(icis) == 4`, later-listed `tools/coda-pairs.csv` views dropped) in `S01`, is `ln(ICI4 / ICI1)` systematically nonzero across normalized dates and units?

## Results
| Spec | Units | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive units |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 55 | 1358 | -0.3034 | [-0.3341, -0.2694] | 0.0001 | 1/55 |
| `G1` | 26 | 1032 | -0.3031 | [-0.3324, -0.2728] | 0.0001 | 0/26 |
| `G2` | 10 | 1351 | -0.3186 | [-0.3620, -0.2742] | 0.0023 | 0/10 |
| `G3` | 46 | 1002 | -0.3012 | [-0.3368, -0.2644] | 0.0001 | 1/46 |
| `G4` | 9 | 356 | -0.3147 | [-0.3524, -0.2755] | 0.0041 | 0/9 |

## Interpretation & Scope
- `S01` (`DominicaCodas.csv`, SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`) normalizes `/` and `-` date separators to `DD/MM/YYYY`, stops at the first missing/nonpositive ICI, enforces `nClicks == len(icis) + 1`, and drops later-listed dual-tag views from `tools/coda-pairs.csv` (`table == 'DominicaCodas'`) directly in `P1`.
- `G2` computes each `(unit, date)` score separately before averaging across dates within each social unit; `G3` and `G4` split early (`<= 2014`) vs. later (`>= 2015`) field years.
- No discovery or translation check changed. This is a within-coda structural measurement on a reused catalogue with no listener-response claim.

## Strongest Limitation & Next Decisive Test
- Reused `S01` codas lack synchronous recipient movement tracks, so within-coda interval structure cannot test inter-whale behavioral prediction.
- Next decisive test: test whether interval structure predicts an independently tagged listener's next behavioral change on new multi-tag recordings.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=1.110e-16).
```bash
D=$(mktemp -d)
python3 experiments/s01-5r1-ici4-vs-ici1-ratio/score.py --self-test
python3 experiments/s01-5r1-ici4-vs-ici1-ratio/score.py --data-dir "$DATA_DIR" --json-out "$D/s01-5r1-ici4-vs-ici1-ratio.json"
python3 experiments/s01-5r1-ici4-vs-ici1-ratio/check.py --data-dir "$DATA_DIR" --json-in "$D/s01-5r1-ici4-vs-ici1-ratio.json"
```
