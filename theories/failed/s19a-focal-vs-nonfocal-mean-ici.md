# T-4741 · Focal-annotated vs. non-focal-annotated mean ICI on shared single-view S19A dates

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Dominica tag coda dataset; zero listener or next-move claim) · **Frozen plan commit:** `1bee497c71` · **PR:** [#4741](https://github.com/DenisSergeevitch/whales2human/pull/4741)

## Question
On single-tag-per-calendar-date `S19A` dates containing both `Focal == 1` (focal-annotated) and `Focal == 0` codas with contiguous positive ICIs matching `nClicks - 1`, does mean within-coda ICI differ between `Focal == 1` and `Focal == 0` rows?

## Results
| Spec | Canonical dates | Codas | Mean stat | 95% CI | Exact sign-flip `p` | Positive dates |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 13 | 3016 | 0.0017 | [-0.0190, 0.0238] | 0.8862 | 6/13 |
| `G1` | 13 | 3016 | 0.0017 | [-0.0190, 0.0242] | 0.8862 | 6/13 |
| `G2` | 11 | 1663 | -0.0188 | [-0.0454, 0.0080] | 0.2227 | 4/11 |
| `G3` | 12 | 2223 | -0.0054 | [-0.0221, 0.0103] | 0.5347 | 4/12 |
| `G4` | 10 | 2767 | 0.0031 | [-0.0228, 0.0298] | 0.8633 | 5/10 |

## Interpretation & Scope
- `S19A` (`S19A.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`) normalizes Hebrew month names (`מרץ -> 03`, `מאי -> 05`) so `18` raw `Date` spellings collapse to `14` canonical calendar dates before choosing one tag view per date (`0` dual-tag links).
- `Focal == 1` is treated strictly as a focal-annotation label (not independently verified caller identity), and blank `pair_category` is treated as `"unpaired annotation"` (not solo calling).
- No discovery or translation check changed.

## Strongest Limitation & Next Decisive Test
- Reused `S19A` has only `14` canonical calendar dates after single-tag deduplication and lacks synchronous recipient movement tracks.
- Next decisive test: measure the same relationship on new multi-tag recordings with verified caller attribution and pre-call recipient baselines.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=2.515e-17).
```bash
D=$(mktemp -d)
python3 experiments/s19a-focal-vs-nonfocal-mean-ici/score.py --self-test
python3 experiments/s19a-focal-vs-nonfocal-mean-ici/score.py --data-dir "$DATA_DIR" --json-out "$D/s19a-focal-vs-nonfocal-mean-ici.json"
python3 experiments/s19a-focal-vs-nonfocal-mean-ici/check.py --data-dir "$DATA_DIR" --json-in "$D/s19a-focal-vs-nonfocal-mean-ici.json"
```
