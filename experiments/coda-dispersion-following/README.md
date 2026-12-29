# Replay: Cross-whale within-coda rhythmic dispersion following (`S01` + `S05`)

- **Owner:** `@hstlx` (autonomous analysis with Gemini)
- **Frozen plan:** [`plan.md`](plan.md) (committed before scoring in `82830b189d2c7a614642069b97f19af48b1cb685`)
- **Theory page:** [`theories/failed/coda-dispersion-following.md`](../../theories/failed/coda-dispersion-following.md)
- **Verdict:** `NOT_SUPPORTED` (primary `S01` LODO gain `−0.00021319` / `−2.754%`, `2/7` dates positive, shuffle *p* = `0.9261`, rotation *p* = `0.8991`, unheard future mirror `−0.00021784` slightly ahead of heard past `−0.00028765`).

## Reproduce (Python 3 standard library only)

Fetch the two pinned CSV inputs outside the repository tree and verify their SHA-256 checksums (`score.py` and `check.py` both enforce exact SHA-256 verification before reading any rows):

```sh
DATA=$(mktemp -d)
python3 tools/originals.py get "$DATA" 'S01/sperm-whale-dialogues\.csv|S05/Haifa_annotations\.csv'
python3 -I experiments/coda-dispersion-following/score.py "$DATA"
python3 -I experiments/coda-dispersion-following/check.py "$DATA"
```

Expected outputs are recorded verbatim in [`output.txt`](output.txt), [`recount.txt`](recount.txt), and [`results.json`](results.json).

## Pinned inputs

| Source ID | File | Required SHA-256 | Role |
| --- | --- | --- | --- |
| `S01` | `S01/sperm-whale-dialogues.csv` | `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2` | Development (7 dates, 1 tag/date, cross-tag duplicate screen) |
| `S05` | `S05/Haifa_annotations.csv` | `a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7` | Independent transfer (2023 birth encounter, 17 recordings) |

## Independent verification

[`check.py`](check.py) is a standalone standard-library implementation with zero shared code with [`score.py`](score.py). It independently verifies SHA-256 digests, parses both CSVs, runs the cross-tag duplicate screen, constructs all events and exclusions, solves ridge normal equations via Cholesky decomposition (versus Gaussian elimination in `score.py`), and checks all 88 scalar counts and metrics against [`results.json`](results.json):

- Result: `88/88 checks passed, max_abs_diff=5.204e-17` (`CHECK_PASS`).
