# T-4740 · Focal-annotated vs. non-focal-annotated click count on shared single-view S19A dates

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused Dominica tag coda dataset; zero listener or next-move claim) · **Frozen plan commit:** `398ddd150e` · **PR:** [#4740](https://github.com/DenisSergeevitch/whales2human/pull/4740)

## Question
On single-tag-per-calendar-date `S19A` dates containing both `Focal == 1` (focal-annotated) and `Focal == 0` codas, does mean `nClicks` differ between `Focal == 1` and `Focal == 0` rows?

## Results
| Spec | Canonical dates | Codas | Mean stat | 95% CI | Exact sign-flip `p` | Positive dates |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 13 | 3028 | -0.3932 | [-1.0465, 0.1835] | 0.2666 | 6/13 |
| `G1` | 13 | 3028 | -0.3932 | [-1.0237, 0.1809] | 0.2666 | 6/13 |
| `G2` | 11 | 1671 | 0.0939 | [-0.6274, 0.7034] | 0.8184 | 7/11 |
| `G3` | 12 | 2223 | 0.0000 | [0.0000, 0.0000] | 1.0000 | 0/12 |
| `G4` | 10 | 2778 | -0.2524 | [-0.9214, 0.3410] | 0.5078 | 4/10 |

## Interpretation & Scope
- `S19A` (`S19A.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`) normalizes Hebrew month names (`מרץ -> 03`, `מאי -> 05`) so `18` raw `Date` spellings collapse to `14` canonical calendar dates before choosing one tag view per date (`0` dual-tag links).
- `Focal == 1` is treated strictly as a focal-annotation label (not independently verified caller identity), and blank `pair_category` is treated as `"unpaired annotation"` (not solo calling).
- Note that `G3` (`nClicks == 5`) restricts both groups to 5 clicks and is therefore degenerate (zero difference on every date) by construction; the frozen plan and output are retained for transparency.
- No discovery or translation check changed.

## Strongest Limitation & Next Decisive Test
- Reused `S19A` has only `14` canonical calendar dates after single-tag deduplication and lacks synchronous recipient movement tracks.
- Next decisive test: measure the same relationship on new multi-tag recordings with verified caller attribution and pre-call recipient baselines.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=0.000e+00).
```bash
D=$(mktemp -d)
python3 experiments/s19a-focal-vs-nonfocal-nclicks/score.py --self-test
python3 experiments/s19a-focal-vs-nonfocal-nclicks/score.py --data-dir "$DATA_DIR" --json-out "$D/s19a-focal-vs-nonfocal-nclicks.json"
python3 experiments/s19a-focal-vs-nonfocal-nclicks/check.py --data-dir "$DATA_DIR" --json-in "$D/s19a-focal-vs-nonfocal-nclicks.json"
```
