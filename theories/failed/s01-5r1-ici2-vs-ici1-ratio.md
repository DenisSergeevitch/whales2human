# T-4782 · Second vs. first interval ratio ln(ICI2 / ICI1) in one-copy Dominica 5R1 codas (S01)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Dominica coda catalogue; zero listener or next-move claim) · **Frozen plan commit:** `e95d963771` · **PR:** [#4782](https://github.com/DenisSergeevitch/whales2human/pull/4782)

## Question
In one-copy `5R1` codas (`nClicks == 5`, `len(icis) == 4`, later-listed `tools/coda-pairs.csv` views dropped) in `S01`, is `ln(ICI2 / ICI1)` systematically nonzero across normalized dates and units?

## Results
| Spec | Units | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive units |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 55 | 1358 | -0.0165 | [-0.0407, 0.0085] | 0.2049 | 24/55 |
| `G1` | 26 | 1032 | -0.0246 | [-0.0516, 0.0057] | 0.1135 | 9/26 |
| `G2` | 10 | 1351 | -0.0283 | [-0.0553, 0.0006] | 0.0965 | 3/10 |
| `G3` | 46 | 1002 | -0.0160 | [-0.0446, 0.0126] | 0.2930 | 20/46 |
| `G4` | 9 | 356 | -0.0185 | [-0.0478, 0.0105] | 0.2608 | 4/9 |

## Interpretation & Scope
- `S01` (`DominicaCodas.csv`, SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`) normalizes `/` and `-` date separators to `DD/MM/YYYY`, stops at the first missing/nonpositive ICI, enforces `nClicks == len(icis) + 1`, and drops later-listed dual-tag views from `tools/coda-pairs.csv` (`table == 'DominicaCodas'`) directly in `P1`.
- `G2` computes each `(unit, date)` score separately before averaging across dates within each social unit; `G3` and `G4` split early (`<= 2014`) vs. later (`>= 2015`) field years.
- No discovery or translation check changed. This is a within-coda structural measurement on a reused catalogue with no listener-response claim.

## Strongest Limitation & Next Decisive Test
- Reused `S01` codas lack synchronous recipient movement tracks, so within-coda interval structure cannot test inter-whale behavioral prediction.
- Next decisive test: test whether interval structure predicts an independently tagged listener's next behavioral change on new multi-tag recordings.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=6.939e-18).
```bash
D=$(mktemp -d)
python3 experiments/s01-5r1-ici2-vs-ici1-ratio/score.py --self-test
python3 experiments/s01-5r1-ici2-vs-ici1-ratio/score.py --data-dir "$DATA_DIR" --json-out "$D/s01-5r1-ici2-vs-ici1-ratio.json"
python3 experiments/s01-5r1-ici2-vs-ici1-ratio/check.py --data-dir "$DATA_DIR" --json-in "$D/s01-5r1-ici2-vs-ici1-ratio.json"
```
