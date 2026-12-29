# Cross-Whale Within-Coda Tempo-Slope Following (`coda-slope-following`)

- **Owner:** `@hstlx`
- **Plan commit:** `ccb781cc5245b6fae6376c25d73ee30f1d5b1e63` ([`plan.md`](plan.md))
- **Theory page:** [`theories/failed/coda-slope-following.md`](../../theories/failed/coda-slope-following.md)
- **Verdict:** `NOT_SUPPORTED` (raw LODO gain `+3.461%` fails both within-recording permutation nulls and the unheard future-cue mirror placebo; same-count subset collapses to `+0.094%`; planted-signal calibration confirms `99.2%` power at `k = 0.20` and `100.0%` at `k >= 0.30`).

## Inputs (SHA-256 verified)

Fetch pinned inputs via `python3 tools/originals.py get "$D" 'S01/sperm-whale-dialogues|S05/Haifa_annotations'`:

| Source | File | Expected SHA-256 |
| --- | --- | --- |
| `S01` | `S01/sperm-whale-dialogues.csv` | `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2` |
| `S05` | `S05/Haifa_annotations.csv` | `a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7` |

## Exact Commands

```sh
python3 -I experiments/coda-slope-following/score.py \
  --s01 "$D/S01/sperm-whale-dialogues.csv" \
  --s05 "$D/S05/Haifa_annotations.csv" \
  --out-json experiments/coda-slope-following/results.json

python3 -I experiments/coda-slope-following/check.py \
  --s01 "$D/S01/sperm-whale-dialogues.csv" \
  --s05 "$D/S05/Haifa_annotations.csv" \
  --results experiments/coda-slope-following/results.json
```

## Expected Output

- [`output.txt`](output.txt): `VERDICT: NOT_SUPPORTED`, `1053` eligible `S01` dev events across `7` dates, primary LODO `+3.461%` (`delta = +0.00204506`, `6/7` dates), `shuffle_p = 0.0880`, `rotation_p = 0.0910`, mirror subset (`n = 911`) heard past `+3.710%` vs. unheard future `+3.874%`, same-count subset (`n = 843`) `+0.094%`, frozen `S01` spent transfer (`n = 265`) `+0.010%`, frozen `S05` transfer (`n = 2242`) `+2.808%`.
- [`recount.txt`](recount.txt): `INDEPENDENT CHECK (stdlib-only): 97/97 checks passed, max_abs_diff=1.213e-12` and `ALL CHECKS PASS`.
- [`results.json`](results.json): full machine-readable tables and per-date breakdown.
