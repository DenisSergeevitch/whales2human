# T-4863 · Log ratio ln(ICI4 / ICI3) vs. total duration in one-copy Dominica 1+1+3 codas (S01)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Dominica coda catalogue; zero listener or next-move claim) · **Frozen plan commit:** `3d94b1d883` · **PR:** [#4863](https://github.com/DenisSergeevitch/whales2human/pull/4863)

## Question
In one-copy `1+1+3` codas (`nClicks == 5`, `len(icis) == 4`, later-listed `tools/coda-pairs.csv` views dropped) in `S01`, does scale-invariant `ln(ICI4 / ICI3)` correlate with total duration across normalized dates and units?

## Results
| Spec | Units | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive units |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 56 | 3312 | 0.1369 | [0.0484, 0.2226] | 0.0027 | 39/56 |
| `G1` | 32 | 3045 | 0.2074 | [0.1182, 0.2984] | 0.0001 | 25/32 |
| `G2` | 11 | 3308 | 0.1158 | [-0.0081, 0.2262] | 0.1001 | 8/11 |
| `G3` | 48 | 1551 | 0.0987 | [0.0043, 0.1902] | 0.0433 | 31/48 |
| `G4` | 8 | 1761 | 0.3661 | [0.2251, 0.5091] | 0.0073 | 8/8 |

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
python3 experiments/s01-113-ici43-vs-dur/score.py --self-test
python3 experiments/s01-113-ici43-vs-dur/score.py --data-dir "$DATA_DIR" --json-out "$D/s01-113-ici43-vs-dur.json"
python3 experiments/s01-113-ici43-vs-dur/check.py --data-dir "$DATA_DIR" --json-in "$D/s01-113-ici43-vs-dur.json"
```
