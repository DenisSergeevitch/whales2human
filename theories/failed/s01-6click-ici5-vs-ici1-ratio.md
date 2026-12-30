# T-4730 · Closing vs. opening interval ratio ln(ICI5 / ICI1) in one-copy 6-click Dominica codas (S01)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Dominica coda catalogue; zero listener or next-move claim) · **Frozen plan commit:** `4ddca9e9e7` · **PR:** [#4730](https://github.com/DenisSergeevitch/whales2human/pull/4730)

## Question
In one-copy 6-click Dominica codas (`nClicks == 6`, `len(icis) == 5`, later-listed `tools/coda-pairs.csv` views dropped) in `S01`, is `ln(ICI5 / ICI1)` systematically nonzero across normalized dates and units?

## Results
| Spec | Units | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive units |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 20 | 314 | 0.0049 | [-0.1990, 0.2218] | 0.9654 | 10/20 |
| `G1` | 5 | 165 | -0.3132 | [-0.6119, -0.0137] | 0.2590 | 2/5 |
| `G2` | 8 | 307 | 0.0001 | [-0.1831, 0.1840] | 1.0000 | 4/8 |
| `G3` | 17 | 232 | 0.0964 | [-0.1149, 0.3199] | 0.4166 | 10/17 |
| `G4` | 3 | 82 | -0.5137 | [-0.6157, -0.4515] | 0.2488 | 0/3 |

## Interpretation & Scope
- `S01` (`DominicaCodas.csv`, SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`) normalizes `/` and `-` date separators to `DD/MM/YYYY`, stops at the first missing/nonpositive ICI, enforces `nClicks == len(icis) + 1`, and drops later-listed dual-tag views from `tools/coda-pairs.csv` (`table == 'DominicaCodas'`) directly in `P1`.
- `G2` computes each `(unit, date)` score separately before averaging across dates within each social unit; `G3` and `G4` split early (`<= 2014`) vs. later (`>= 2015`) field years.
- No discovery or translation check changed. This is a within-coda structural measurement on a reused catalogue with no listener-response claim.

## Strongest Limitation & Next Decisive Test
- Reused `S01` codas lack synchronous recipient movement tracks, so within-coda interval structure cannot test inter-whale behavioral prediction.
- Next decisive test: test whether interval structure predicts an independently tagged listener's next behavioral change on new multi-tag recordings.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=2.385e-17).
```bash
D=$(mktemp -d)
python3 experiments/s01-6click-ici5-vs-ici1-ratio/score.py --self-test
python3 experiments/s01-6click-ici5-vs-ici1-ratio/score.py --data-dir "$DATA_DIR" --json-out "$D/s01-6click-ici5-vs-ici1-ratio.json"
python3 experiments/s01-6click-ici5-vs-ici1-ratio/check.py --data-dir "$DATA_DIR" --json-in "$D/s01-6click-ici5-vs-ici1-ratio.json"
```
