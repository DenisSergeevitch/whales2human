# T-4825 · Closing vs. opening interval ratio ln(ICI4 / ICI1) in one-copy Dominica 1+1+3 codas (S01)

**Verdict:** `SUPPORTED` · **Stage:** Stage 3 (reused Dominica coda catalogue; zero listener or next-move claim) · **Frozen plan commit:** `a8f817a4df` · **PR:** [#4825](https://github.com/DenisSergeevitch/whales2human/pull/4825)

## Question
In one-copy `1+1+3` codas (`nClicks == 5`, `len(icis) == 4`, later-listed `tools/coda-pairs.csv` views dropped) in `S01`, is `ln(ICI4 / ICI1)` systematically nonzero across normalized dates and units?

## Results
| Spec | Units | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive units |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 56 | 3312 | -0.6795 | [-0.7089, -0.6489] | 0.0001 | 0/56 |
| `G1` | 32 | 3045 | -0.7056 | [-0.7303, -0.6801] | 0.0001 | 0/32 |
| `G2` | 11 | 3308 | -0.6812 | [-0.7074, -0.6525] | 0.0015 | 0/11 |
| `G3` | 48 | 1551 | -0.6712 | [-0.7059, -0.6374] | 0.0001 | 0/48 |
| `G4` | 8 | 1761 | -0.7290 | [-0.7647, -0.6831] | 0.0095 | 0/8 |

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
python3 experiments/s01-113-ici4-vs-ici1-ratio/score.py --self-test
python3 experiments/s01-113-ici4-vs-ici1-ratio/score.py --data-dir "$DATA_DIR" --json-out "$D/s01-113-ici4-vs-ici1-ratio.json"
python3 experiments/s01-113-ici4-vs-ici1-ratio/check.py --data-dir "$DATA_DIR" --json-in "$D/s01-113-ici4-vs-ici1-ratio.json"
```
