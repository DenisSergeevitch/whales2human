# T-4884 · Closing-to-opening ratio ln(ICI3 / ICI1) vs. total duration in one-copy 4-click Dominica codas (S01)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Dominica coda catalogue; zero listener or next-move claim) · **Frozen plan commit:** `fd368f6281` · **PR:** [#4884](https://github.com/DenisSergeevitch/whales2human/pull/4884)

## Question
In one-copy 4-click Dominica codas (`nClicks == 4`, `len(icis) == 3`, later-listed `tools/coda-pairs.csv` views dropped) in `S01`, does scale-invariant `ln(ICI3 / ICI1)` correlate with total duration across normalized dates and units?

## Results
| Spec | Units | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive units |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 29 | 746 | -0.1965 | [-0.3490, -0.0371] | 0.0191 | 9/29 |
| `G1` | 9 | 513 | -0.1974 | [-0.4076, 0.0187] | 0.1311 | 3/9 |
| `G2` | 7 | 742 | -0.3169 | [-0.5234, -0.1532] | 0.0150 | 0/7 |
| `G3` | 27 | 499 | -0.1811 | [-0.3411, -0.0147] | 0.0417 | 9/27 |
| `G4` | 2 | 247 | -0.4053 | [-0.6019, -0.2087] | 0.4970 | 0/2 |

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
python3 experiments/s01-4click-ici31-vs-dur/score.py --self-test
python3 experiments/s01-4click-ici31-vs-dur/score.py --data-dir "$DATA_DIR" --json-out "$D/s01-4click-ici31-vs-dur.json"
python3 experiments/s01-4click-ici31-vs-dur/check.py --data-dir "$DATA_DIR" --json-in "$D/s01-4click-ici31-vs-dur.json"
```
