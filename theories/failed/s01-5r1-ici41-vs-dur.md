# T-4883 · Closing-to-opening ratio ln(ICI4 / ICI1) vs. total duration in one-copy Dominica 5R1 codas (S01)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Dominica coda catalogue; zero listener or next-move claim) · **Frozen plan commit:** `23b45de181` · **PR:** [#4883](https://github.com/DenisSergeevitch/whales2human/pull/4883)

## Question
In one-copy `5R1` codas (`nClicks == 5`, `len(icis) == 4`, later-listed `tools/coda-pairs.csv` views dropped) in `S01`, does scale-invariant `ln(ICI4 / ICI1)` correlate with total duration across normalized dates and units?

## Results
| Spec | Units | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive units |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 55 | 1358 | -0.1080 | [-0.1835, -0.0308] | 0.0095 | 19/55 |
| `G1` | 26 | 1032 | -0.1820 | [-0.2517, -0.1147] | 0.0001 | 5/26 |
| `G2` | 10 | 1351 | -0.1187 | [-0.1813, -0.0522] | 0.0144 | 2/10 |
| `G3` | 46 | 1002 | -0.0786 | [-0.1595, 0.0053] | 0.0706 | 17/46 |
| `G4` | 9 | 356 | -0.2584 | [-0.4212, -0.0960] | 0.0336 | 2/9 |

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
python3 experiments/s01-5r1-ici41-vs-dur/score.py --self-test
python3 experiments/s01-5r1-ici41-vs-dur/score.py --data-dir "$DATA_DIR" --json-out "$D/s01-5r1-ici41-vs-dur.json"
python3 experiments/s01-5r1-ici41-vs-dur/check.py --data-dir "$DATA_DIR" --json-in "$D/s01-5r1-ici41-vs-dur.json"
```
