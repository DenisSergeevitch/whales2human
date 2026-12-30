# T-4733 · Within-date duration difference between one-copy 1+1+3 and 5R1 Dominica codas (S01)

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Dominica coda catalogue; zero listener or next-move claim) · **Frozen plan commit:** `543dba18fa` · **PR:** [#4733](https://github.com/DenisSergeevitch/whales2human/pull/4733)

## Question
On normalized `S01` dates with `>= 6` one-copy `1+1+3` codas and `>= 6` one-copy `5R1` codas (later-listed `tools/coda-pairs.csv` views dropped), is `mean(dur_{1+1+3}) - mean(dur_{5R1})` systematically nonzero across dates and units?

## Results
| Spec | Units | Codas | Mean stat | 95% CI | Two-sided sign-flip `p` | Positive units |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 33 | 3562 | 0.7069 | [0.6509, 0.7616] | 0.0001 | 33/33 |
| `G1` | 24 | 3251 | 0.7143 | [0.6599, 0.7697] | 0.0001 | 24/24 |
| `G2` | 10 | 3275 | 0.7047 | [0.6441, 0.7623] | 0.0024 | 10/10 |
| `G3` | 26 | 1827 | 0.6987 | [0.6318, 0.7655] | 0.0001 | 26/26 |
| `G4` | 7 | 1735 | 0.7375 | [0.6495, 0.8118] | 0.0155 | 7/7 |

## Interpretation & Scope
- `S01` (`DominicaCodas.csv`, SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`) normalizes `/` and `-` date separators to `DD/MM/YYYY`, stops at the first missing/nonpositive ICI, enforces `nClicks == len(icis) + 1`, and drops later-listed dual-tag views from `tools/coda-pairs.csv` (`table == 'DominicaCodas'`) directly in `P1`.
- `G2` computes each `(unit, date)` score separately before averaging across dates within each social unit; `G3` and `G4` split early (`<= 2014`) vs. later (`>= 2015`) field years.
- Note that `G4` has 7 qualifying later dates, placing the exact two-sided sign-flip minimum at `2 / 2^7 = 0.015625` (below the `< 0.01` threshold's resolution).
- No discovery or translation check changed. This is a within-coda structural measurement on a reused catalogue with no listener-response claim.

## Strongest Limitation & Next Decisive Test
- Reused `S01` codas lack synchronous recipient movement tracks, so within-coda interval structure cannot test inter-whale behavioral prediction.
- Next decisive test: test whether interval structure predicts an independently tagged listener's next behavioral change on new multi-tag recordings.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=3.331e-16).
```bash
D=$(mktemp -d)
python3 experiments/s01-113-vs-5r1-duration-gap/score.py --self-test
python3 experiments/s01-113-vs-5r1-duration-gap/score.py --data-dir "$DATA_DIR" --json-out "$D/s01-113-vs-5r1-duration-gap.json"
python3 experiments/s01-113-vs-5r1-duration-gap/check.py --data-dir "$DATA_DIR" --json-in "$D/s01-113-vs-5r1-duration-gap.json"
```
