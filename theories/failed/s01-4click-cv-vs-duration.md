# T-4785 · Interval CV vs. total duration in one-copy 4-click Dominica codas (S01)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Dominica coda catalogue; zero listener or next-move claim) · **Frozen plan commit:** `7eb0c9a4d9` · **PR:** [#4785](https://github.com/DenisSergeevitch/whales2human/pull/4785)

## Question
In one-copy 4-click Dominica codas (`nClicks == 4`, `len(icis) == 3`, later-listed `tools/coda-pairs.csv` views dropped) in `S01`, does scale-invariant within-coda interval CV (`sd(ICIs) / mean(ICIs)`) correlate with total duration across normalized dates and units?

## Results
| Spec | Units | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive units |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 29 | 746 | 0.0674 | [-0.0682, 0.2009] | 0.3420 | 15/29 |
| `G1` | 9 | 513 | -0.0525 | [-0.2374, 0.1315] | 0.6234 | 4/9 |
| `G2` | 7 | 742 | 0.0762 | [-0.1689, 0.3340] | 0.6087 | 4/7 |
| `G3` | 27 | 499 | 0.0775 | [-0.0685, 0.2214] | 0.3101 | 14/27 |
| `G4` | 2 | 247 | -0.0694 | [-0.2549, 0.1161] | 1.0000 | 1/2 |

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
python3 experiments/s01-4click-cv-vs-duration/score.py --self-test
python3 experiments/s01-4click-cv-vs-duration/score.py --data-dir "$DATA_DIR" --json-out "$D/s01-4click-cv-vs-duration.json"
python3 experiments/s01-4click-cv-vs-duration/check.py --data-dir "$DATA_DIR" --json-in "$D/s01-4click-cv-vs-duration.json"
```
