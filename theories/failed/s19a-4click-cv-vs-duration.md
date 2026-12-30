# T-4868 · Interval CV vs. total duration in single-view 4-click S19A codas

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Dominica tag coda dataset; zero listener or next-move claim) · **Frozen plan commit:** `a4b37d3943` · **PR:** [#4868](https://github.com/DenisSergeevitch/whales2human/pull/4868)

## Question
In single-tag-per-calendar-date 4-click `S19A` codas (`nClicks == 4`, contiguous ICIs matching `nClicks - 1`, 14 canonical calendar dates), does scale-invariant interval CV (`sd / mean`) correlate with total duration?

## Results
| Spec | Canonical dates | Codas | Mean stat | 95% CI | Exact sign-flip `p` | Positive dates |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 3 | 274 | -0.0906 | [-0.3153, 0.1240] | 0.7500 | 1/3 |
| `G1` | 3 | 274 | -0.0906 | [-0.3153, 0.1240] | 0.7500 | 1/3 |
| `G2` | 1 | 18 | 0.1001 | [0.1001, 0.1001] | 1.0000 | 1/1 |
| `G3` | 3 | 176 | -0.1219 | [-0.3103, 0.0531] | 0.5000 | 1/3 |
| `G4` | 2 | 246 | -0.0957 | [-0.3153, 0.1240] | 1.0000 | 1/2 |

## Interpretation & Scope
- `S19A` (`S19A.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`) normalizes Hebrew month names (`מרץ -> 03`, `מאי -> 05`) so `18` raw `Date` spellings collapse to `14` canonical calendar dates before choosing one tag view per date (`0` dual-tag links).
- `Focal == 1` is treated strictly as a focal-annotation label (not independently verified caller identity), and blank `pair_category` is treated as `"unpaired annotation"` (not solo calling).
- No discovery or translation check changed.

## Strongest Limitation & Next Decisive Test
- Reused `S19A` has only `14` canonical calendar dates after single-tag deduplication and lacks synchronous recipient movement tracks.
- Next decisive test: measure the same relationship on new multi-tag recordings with verified caller attribution and pre-call recipient baselines.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=2.776e-17).
```bash
D=$(mktemp -d)
python3 experiments/s19a-4click-cv-vs-duration/score.py --self-test
python3 experiments/s19a-4click-cv-vs-duration/score.py --data-dir "$DATA_DIR" --json-out "$D/s19a-4click-cv-vs-duration.json"
python3 experiments/s19a-4click-cv-vs-duration/check.py --data-dir "$DATA_DIR" --json-in "$D/s19a-4click-cv-vs-duration.json"
```
