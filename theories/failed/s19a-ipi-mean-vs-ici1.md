# T-4737 · Mean within-coda IPI vs. opening interval (ICI1) in single-view S19A codas

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Dominica tag coda dataset; zero listener or next-move claim) · **Frozen plan commit:** `d184aa7ab9` · **PR:** [#4737](https://github.com/DenisSergeevitch/whales2human/pull/4737)

## Question
In single-tag-per-calendar-date `S19A` codas (14 canonical calendar dates) with finite positive `IPI` values and contiguous positive ICIs matching `nClicks - 1`, does mean `IPI` correlate with `ICI1`?

## Results
| Spec | Canonical dates | Codas | Mean stat | 95% CI | Exact sign-flip `p` | Positive dates |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 14 | 3071 | -0.0053 | [-0.1017, 0.0938] | 0.9203 | 6/14 |
| `G1` | 14 | 3071 | -0.0053 | [-0.1030, 0.0946] | 0.9203 | 6/14 |
| `G2` | 13 | 1147 | 0.0215 | [-0.1386, 0.1918] | 0.8062 | 7/13 |
| `G3` | 14 | 1788 | -0.0120 | [-0.1423, 0.1035] | 0.8562 | 8/14 |
| `G4` | 11 | 2823 | -0.0225 | [-0.1144, 0.0735] | 0.6650 | 4/11 |

## Interpretation & Scope
- `S19A` (`S19A.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`) normalizes Hebrew month names (`מרץ -> 03`, `מאי -> 05`) so `18` raw `Date` spellings collapse to `14` canonical calendar dates before choosing one tag view per date (`0` dual-tag links).
- `Focal == 1` is treated strictly as a focal-annotation label (not independently verified caller identity), and blank `pair_category` is treated as `"unpaired annotation"` (not solo calling).
- Rows containing the `65535` missing-value sentinel in `IPI` columns (e.g., `IPI1` on `S19A` line 40) are excluded.
- No discovery or translation check changed.

## Strongest Limitation & Next Decisive Test
- Reused `S19A` has only `14` canonical calendar dates after single-tag deduplication and lacks synchronous recipient movement tracks.
- Next decisive test: measure the same relationship on new multi-tag recordings with verified caller attribution and pre-call recipient baselines.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=1.041e-17).
```bash
D=$(mktemp -d)
python3 experiments/s19a-ipi-mean-vs-ici1/score.py --self-test
python3 experiments/s19a-ipi-mean-vs-ici1/score.py --data-dir "$DATA_DIR" --json-out "$D/s19a-ipi-mean-vs-ici1.json"
python3 experiments/s19a-ipi-mean-vs-ici1/check.py --data-dir "$DATA_DIR" --json-in "$D/s19a-ipi-mean-vs-ici1.json"
```
