# T-4732 · Interval CV vs. total duration in one-copy 5-click Dominica codas (S01)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Dominica coda catalogue; zero listener or next-move claim) · **Frozen plan commit:** `60de8c679c` · **PR:** [#4732](https://github.com/DenisSergeevitch/whales2human/pull/4732)

## Question
In one-copy 5-click Dominica codas (`nClicks == 5`, `len(icis) == 4`, later-listed `tools/coda-pairs.csv` views dropped) in `S01`, does scale-invariant within-coda interval CV (`sd(ICIs) / mean(ICIs)`) correlate with total duration across normalized dates and units?

## Results
| Spec | Units | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive units |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 87 | 5965 | 0.3729 | [0.2776, 0.4637] | 0.0001 | 70/87 |
| `G1` | 57 | 5577 | 0.4242 | [0.3001, 0.5362] | 0.0001 | 47/57 |
| `G2` | 13 | 5950 | 0.2332 | [-0.0009, 0.4347] | 0.0713 | 10/13 |
| `G3` | 76 | 3575 | 0.3408 | [0.2432, 0.4378] | 0.0001 | 60/76 |
| `G4` | 11 | 2390 | 0.5946 | [0.3686, 0.7711] | 0.0043 | 10/11 |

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
python3 experiments/s01-5click-cv-vs-duration/score.py --self-test
python3 experiments/s01-5click-cv-vs-duration/score.py --data-dir "$DATA_DIR" --json-out "$D/s01-5click-cv-vs-duration.json"
python3 experiments/s01-5click-cv-vs-duration/check.py --data-dir "$DATA_DIR" --json-in "$D/s01-5click-cv-vs-duration.json"
```
