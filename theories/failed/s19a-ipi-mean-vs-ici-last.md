# T-4738 · Mean within-coda IPI vs. closing interval (ICI_last) in single-view S19A codas

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Dominica tag coda dataset; zero listener or next-move claim) · **Frozen plan commit:** `f25b126f2d` · **PR:** [#4738](https://github.com/DenisSergeevitch/whales2human/pull/4738)

## Question
In single-tag-per-calendar-date `S19A` codas (14 canonical calendar dates) with finite positive `IPI` values and contiguous positive ICIs matching `nClicks - 1`, does mean `IPI` correlate with `ICI_last`?

## Results
| Spec | Canonical dates | Codas | Mean stat | 95% CI | Exact sign-flip `p` | Positive dates |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 14 | 3071 | 0.0869 | [-0.0295, 0.1973] | 0.1713 | 9/14 |
| `G1` | 14 | 3071 | 0.0869 | [-0.0277, 0.1969] | 0.1713 | 9/14 |
| `G2` | 13 | 1147 | -0.0351 | [-0.1631, 0.0955] | 0.6116 | 5/13 |
| `G3` | 14 | 1788 | 0.0714 | [-0.0316, 0.1679] | 0.1981 | 11/14 |
| `G4` | 11 | 2823 | 0.0990 | [-0.0373, 0.2214] | 0.1816 | 8/11 |

## Interpretation & Scope
- `S19A` (`S19A.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`) normalizes Hebrew month names (`מרץ -> 03`, `מאי -> 05`) so `18` raw `Date` spellings collapse to `14` canonical calendar dates before choosing one tag view per date (`0` dual-tag links).
- `Focal == 1` is treated strictly as a focal-annotation label (not independently verified caller identity), and blank `pair_category` is treated as `"unpaired annotation"` (not solo calling).
- Rows containing the `65535` missing-value sentinel in `IPI` columns (e.g., `IPI1` on `S19A` line 40) are excluded.
- No discovery or translation check changed.

## Strongest Limitation & Next Decisive Test
- Reused `S19A` has only `14` canonical calendar dates after single-tag deduplication and lacks synchronous recipient movement tracks.
- Next decisive test: measure the same relationship on new multi-tag recordings with verified caller attribution and pre-call recipient baselines.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=1.388e-17).
```bash
D=$(mktemp -d)
python3 experiments/s19a-ipi-mean-vs-ici-last/score.py --self-test
python3 experiments/s19a-ipi-mean-vs-ici-last/score.py --data-dir "$DATA_DIR" --json-out "$D/s19a-ipi-mean-vs-ici-last.json"
python3 experiments/s19a-ipi-mean-vs-ici-last/check.py --data-dir "$DATA_DIR" --json-in "$D/s19a-ipi-mean-vs-ici-last.json"
```
