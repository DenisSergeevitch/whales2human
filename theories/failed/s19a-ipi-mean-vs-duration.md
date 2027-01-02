# T-4869 · Mean within-coda IPI vs. coda duration in single-view S19A codas

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Dominica tag coda dataset; zero listener or next-move claim) · **Frozen plan commit:** `52b2e69f8d` · **PR:** [#4869](https://github.com/DenisSergeevitch/whales2human/pull/4869)

## Question
In single-tag-per-calendar-date `S19A` codas (14 canonical calendar dates) with finite positive `IPI` values, does mean `IPI` correlate with coda `Duration`?

## Results
| Spec | Canonical dates | Codas | Mean stat | 95% CI | Exact sign-flip `p` | Positive dates |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 14 | 3082 | 0.0389 | [-0.0746, 0.1465] | 0.5150 | 8/14 |
| `G1` | 14 | 3082 | 0.0389 | [-0.0787, 0.1457] | 0.5150 | 8/14 |
| `G2` | 13 | 1149 | 0.0551 | [-0.0897, 0.1946] | 0.4680 | 8/13 |
| `G3` | 14 | 1796 | 0.0371 | [-0.0745, 0.1412] | 0.5267 | 8/14 |
| `G4` | 11 | 2833 | 0.0139 | [-0.1060, 0.1241] | 0.8232 | 6/11 |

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
python3 experiments/s19a-ipi-mean-vs-duration/score.py --self-test
python3 experiments/s19a-ipi-mean-vs-duration/score.py --data-dir "$DATA_DIR" --json-out "$D/s19a-ipi-mean-vs-duration.json"
python3 experiments/s19a-ipi-mean-vs-duration/check.py --data-dir "$DATA_DIR" --json-in "$D/s19a-ipi-mean-vs-duration.json"
```
