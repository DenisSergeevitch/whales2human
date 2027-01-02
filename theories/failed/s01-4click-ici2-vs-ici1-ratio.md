# T-4729 · Second vs. first interval ratio ln(ICI2 / ICI1) in one-copy 4-click Dominica codas (S01)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Dominica coda catalogue; zero listener or next-move claim) · **Frozen plan commit:** `785e0eb7bc` · **PR:** [#4729](https://github.com/DenisSergeevitch/whales2human/pull/4729)

## Question
In one-copy 4-click Dominica codas (`nClicks == 4`, `len(icis) == 3`, later-listed `tools/coda-pairs.csv` views dropped) in `S01`, is `ln(ICI2 / ICI1)` systematically nonzero across normalized dates and units?

## Results
| Spec | Units | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive units |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 29 | 746 | -0.3642 | [-0.4824, -0.2524] | 0.0001 | 3/29 |
| `G1` | 9 | 513 | -0.3402 | [-0.5592, -0.1395] | 0.0099 | 1/9 |
| `G2` | 7 | 742 | -0.3082 | [-0.6113, -0.0589] | 0.0927 | 2/7 |
| `G3` | 27 | 499 | -0.3901 | [-0.5112, -0.2766] | 0.0001 | 2/27 |
| `G4` | 2 | 247 | -0.0141 | [-0.0345, 0.0062] | 1.0000 | 1/2 |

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
python3 experiments/s01-4click-ici2-vs-ici1-ratio/score.py --self-test
python3 experiments/s01-4click-ici2-vs-ici1-ratio/score.py --data-dir "$DATA_DIR" --json-out "$D/s01-4click-ici2-vs-ici1-ratio.json"
python3 experiments/s01-4click-ici2-vs-ici1-ratio/check.py --data-dir "$DATA_DIR" --json-in "$D/s01-4click-ici2-vs-ici1-ratio.json"
```
