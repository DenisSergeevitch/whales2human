# T-4827 · Interval CV vs. total duration in one-copy 6-click Dominica codas (S01)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Dominica coda catalogue; zero listener or next-move claim) · **Frozen plan commit:** `a1fa611770` · **PR:** [#4827](https://github.com/DenisSergeevitch/whales2human/pull/4827)

## Question
In one-copy 6-click Dominica codas (`nClicks == 6`, `len(icis) == 5`, later-listed `tools/coda-pairs.csv` views dropped) in `S01`, does scale-invariant within-coda interval CV (`sd / mean`) correlate with total duration across normalized dates and units?

## Results
| Spec | Units | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive units |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 20 | 314 | 0.2333 | [-0.0163, 0.4616] | 0.0803 | 15/20 |
| `G1` | 5 | 165 | 0.0454 | [-0.4783, 0.5691] | 0.8718 | 3/5 |
| `G2` | 8 | 307 | 0.2138 | [-0.1510, 0.5397] | 0.2837 | 6/8 |
| `G3` | 17 | 232 | 0.1487 | [-0.1116, 0.3943] | 0.2828 | 12/17 |
| `G4` | 3 | 82 | 0.7127 | [0.5879, 0.8727] | 0.2495 | 3/3 |

## Interpretation & Scope
- `S01` (`DominicaCodas.csv`, SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`) normalizes `/` and `-` date separators to `DD/MM/YYYY`, stops at the first missing/nonpositive ICI, enforces `nClicks == len(icis) + 1`, and drops later-listed dual-tag views from `tools/coda-pairs.csv` (`table == 'DominicaCodas'`) directly in `P1`.
- `G2` computes each `(unit, date)` score separately before averaging across dates within each social unit; `G3` and `G4` split early (`<= 2014`) vs. later (`>= 2015`) field years.
- No discovery or translation check changed. This is a within-coda structural measurement on a reused catalogue with no listener-response claim.

## Strongest Limitation & Next Decisive Test
- Reused `S01` codas lack synchronous recipient movement tracks, so within-coda interval structure cannot test inter-whale behavioral prediction.
- Next decisive test: test whether interval structure predicts an independently tagged listener's next behavioral change on new multi-tag recordings.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=5.551e-17).
```bash
D=$(mktemp -d)
python3 experiments/s01-6click-cv-vs-duration/score.py --self-test
python3 experiments/s01-6click-cv-vs-duration/score.py --data-dir "$DATA_DIR" --json-out "$D/s01-6click-cv-vs-duration.json"
python3 experiments/s01-6click-cv-vs-duration/check.py --data-dir "$DATA_DIR" --json-in "$D/s01-6click-cv-vs-duration.json"
```
