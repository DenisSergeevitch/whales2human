# T-4728 · Closing vs. opening interval ratio ln(ICI3 / ICI1) in one-copy 4-click Dominica codas (S01)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Dominica coda catalogue; zero listener or next-move claim) · **Frozen plan commit:** `a43d276d4b` · **PR:** [#4728](https://github.com/DenisSergeevitch/whales2human/pull/4728)

## Question
In one-copy 4-click Dominica codas (`nClicks == 4`, `len(icis) == 3`, later-listed `tools/coda-pairs.csv` views dropped) in `S01`, is `ln(ICI3 / ICI1)` systematically nonzero across normalized dates and units?

## Results
| Spec | Units | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive units |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 29 | 746 | -0.5150 | [-0.6728, -0.3598] | 0.0001 | 4/29 |
| `G1` | 9 | 513 | -0.4797 | [-0.7534, -0.2155] | 0.0152 | 1/9 |
| `G2` | 7 | 742 | -0.3443 | [-0.7066, 0.0195] | 0.1694 | 2/7 |
| `G3` | 27 | 499 | -0.5535 | [-0.7166, -0.3960] | 0.0001 | 3/27 |
| `G4` | 2 | 247 | 0.0039 | [-0.0595, 0.0673] | 1.0000 | 1/2 |

## Interpretation & Scope
- `S01` (`DominicaCodas.csv`, SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`) normalizes `/` and `-` date separators to `DD/MM/YYYY`, stops at the first missing/nonpositive ICI, enforces `nClicks == len(icis) + 1`, and drops later-listed dual-tag views from `tools/coda-pairs.csv` (`table == 'DominicaCodas'`) directly in `P1`.
- `G2` computes each `(unit, date)` score separately before averaging across dates within each social unit; `G3` and `G4` split early (`<= 2014`) vs. later (`>= 2015`) field years.
- No discovery or translation check changed. This is a within-coda structural measurement on a reused catalogue with no listener-response claim.

## Strongest Limitation & Next Decisive Test
- Reused `S01` codas lack synchronous recipient movement tracks, so within-coda interval structure cannot test inter-whale behavioral prediction.
- Next decisive test: test whether interval structure predicts an independently tagged listener's next behavioral change on new multi-tag recordings.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=0.000e+00).
```bash
D=$(mktemp -d)
python3 experiments/s01-4click-ici3-vs-ici1-ratio/score.py --self-test
python3 experiments/s01-4click-ici3-vs-ici1-ratio/score.py --data-dir "$DATA_DIR" --json-out "$D/s01-4click-ici3-vs-ici1-ratio.json"
python3 experiments/s01-4click-ici3-vs-ici1-ratio/check.py --data-dir "$DATA_DIR" --json-in "$D/s01-4click-ici3-vs-ici1-ratio.json"
```
