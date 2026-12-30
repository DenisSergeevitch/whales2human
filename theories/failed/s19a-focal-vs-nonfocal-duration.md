# T-4739 · Focal-annotated vs. non-focal-annotated coda duration on shared single-view S19A dates

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Dominica tag coda dataset; zero listener or next-move claim) · **Frozen plan commit:** `48a0a4944c` · **PR:** [#4739](https://github.com/DenisSergeevitch/whales2human/pull/4739)

## Question
On single-tag-per-calendar-date `S19A` dates (14 canonical calendar dates) containing both `Focal == 1` (focal-annotated, not independently verified caller) and `Focal == 0` codas, does mean coda `Duration` differ between `Focal == 1` and `Focal == 0` rows?

## Results
| Spec | Canonical dates | Codas | Mean stat | 95% CI | Exact sign-flip `p` | Positive dates |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 13 | 3028 | -0.0121 | [-0.0892, 0.0634] | 0.7717 | 5/13 |
| `G1` | 13 | 3028 | -0.0121 | [-0.0867, 0.0687] | 0.7717 | 5/13 |
| `G2` | 11 | 1671 | -0.0489 | [-0.1525, 0.0761] | 0.4492 | 2/11 |
| `G3` | 12 | 2223 | -0.0217 | [-0.0886, 0.0440] | 0.5347 | 4/12 |
| `G4` | 10 | 2778 | 0.0081 | [-0.0920, 0.1098] | 0.8555 | 5/10 |

## Interpretation & Scope
- `S19A` (`S19A.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`) normalizes Hebrew month names (`מרץ -> 03`, `מאי -> 05`) so `18` raw `Date` spellings collapse to `14` canonical calendar dates before choosing one tag view per date (`0` dual-tag links).
- `Focal == 1` is treated strictly as a focal-annotation label (not independently verified caller identity), and blank `pair_category` is treated as `"unpaired annotation"` (not solo calling).
- No discovery or translation check changed.

## Strongest Limitation & Next Decisive Test
- Reused `S19A` has only `14` canonical calendar dates after single-tag deduplication and lacks synchronous recipient movement tracks.
- Next decisive test: measure the same relationship on new multi-tag recordings with verified caller attribution and pre-call recipient baselines.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=2.082e-17).
```bash
D=$(mktemp -d)
python3 experiments/s19a-focal-vs-nonfocal-duration/score.py --self-test
python3 experiments/s19a-focal-vs-nonfocal-duration/score.py --data-dir "$DATA_DIR" --json-out "$D/s19a-focal-vs-nonfocal-duration.json"
python3 experiments/s19a-focal-vs-nonfocal-duration/check.py --data-dir "$DATA_DIR" --json-in "$D/s19a-focal-vs-nonfocal-duration.json"
```
