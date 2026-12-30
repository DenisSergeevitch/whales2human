# T-4791 · Log interval ratio ln(ICI2 / ICI1) vs. duration in single-view 5-click S19A codas

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Dominica tag coda dataset; zero listener or next-move claim) · **Frozen plan commit:** `684c3010a3` · **PR:** [#4791](https://github.com/DenisSergeevitch/whales2human/pull/4791)

## Question
In single-tag-per-calendar-date 5-click `S19A` codas (`nClicks == 5`, contiguous ICIs matching `nClicks - 1`, 14 canonical calendar dates), does scale-invariant `ln(ICI2 / ICI1)` correlate with total coda duration?

## Results
| Spec | Canonical dates | Codas | Mean stat | 95% CI | Exact sign-flip `p` | Positive dates |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 14 | 2382 | -0.1237 | [-0.2343, -0.0038] | 0.0718 | 4/14 |
| `G1` | 14 | 2382 | -0.1237 | [-0.2404, -0.0011] | 0.0718 | 4/14 |
| `G2` | 12 | 930 | -0.0795 | [-0.1974, 0.0426] | 0.2456 | 5/12 |
| `G3` | 14 | 1380 | -0.1335 | [-0.2761, 0.0171] | 0.1045 | 4/14 |
| `G4` | 11 | 2202 | -0.1450 | [-0.2535, -0.0209] | 0.0508 | 2/11 |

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
python3 experiments/s19a-5click-ici21-vs-dur/score.py --self-test
python3 experiments/s19a-5click-ici21-vs-dur/score.py --data-dir "$DATA_DIR" --json-out "$D/s19a-5click-ici21-vs-dur.json"
python3 experiments/s19a-5click-ici21-vs-dur/check.py --data-dir "$DATA_DIR" --json-in "$D/s19a-5click-ici21-vs-dur.json"
```
