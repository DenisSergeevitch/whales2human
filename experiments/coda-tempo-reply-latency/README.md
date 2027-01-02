# Replay: Does one whale's coda tempo predict the other whale's reply latency?

- **Result:** [`theories/failed/coda-tempo-reply-latency.md`](../../theories/failed/coda-tempo-reply-latency.md) (`FAIL_NOT_SUPPORTED`)
- **Frozen plan:** [`plan.md`](plan.md) (committed at `fce4c7c3` before scoring)
- **Primary scorer:** [`score.py`](score.py) (Python 3.11+ with NumPy)
- **Independent verifier:** [`check.py`](check.py) (Python 3.11+ standard library only, no shared code with `score.py`)

## Required input

Download `sperm-whale-dialogues.csv` from [S01 Dominica dialogues](../../SOURCES.md#s01-dominica-dialogues) (Sharma et al. 2024, Project CETI / Dominica Sperm Whale Project, revision `7228c8eed2cc27ddd23b74c51aeccec9d762389e`) outside the repository:

- URL: `https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv`
- Expected SHA-256: `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2` (verified automatically by `score.py`).

## Commands

Run from the repository root:

```sh
python3 -I experiments/coda-tempo-reply-latency/score.py \
  --dialogues "$D/S01/sperm-whale-dialogues.csv" \
  --coda-pairs tools/coda-pairs.csv

python3 -I experiments/coda-tempo-reply-latency/check.py \
  --dialogues "$D/S01/sperm-whale-dialogues.csv" \
  --coda-pairs tools/coda-pairs.csv
```

Planned selection, added after review on 2027-01-02:

```sh
python3 -I experiments/coda-tempo-reply-latency/score_planned.py \
  --dialogues "$D/S01/sperm-whale-dialogues.csv" \
  --coda-pairs tools/coda-pairs.csv

python3 -I experiments/coda-tempo-reply-latency/check_planned.py \
  --dialogues "$D/S01/sperm-whale-dialogues.csv" \
  --coda-pairs tools/coda-pairs.csv
```

## Expected output

- `score.py`: `VERDICT: FAIL_NOT_SUPPORTED`, `qualified_triplets: 1262`, `qualified_quadruplets: 1149`, primary equal-date LODO gain `+0.001431` (95% CI `[-0.003827, +0.006681]`, pooled `-0.001492`, within-`REC` permutation `p_one=0.1764`), causal contrast `Heard (+0.002076) - Unheard (+0.002704) = -0.000628` (95% CI `[-0.002441, +0.001159]`).
- `check.py`: `CHECK rows=3840 triplets=1262 quads=1149`, `eq_gain=+0.001430916923`, `pooled_gain=-0.001492018101`, `delta=-0.000628000730`, `CHECK_PASS`.
- `score_planned.py`: `VERDICT: FAIL_NOT_SUPPORTED`, `qualified_triplets: 1356`, `qualified_quadruplets: 1238`, primary equal-date LODO gain `+0.001268` (95% CI `[-0.003519, +0.006073]`, pooled `-0.001412`, within-`REC` permutation `p_one=0.1269`), heard `+0.001837` versus unheard `+0.002162` (delta `-0.000325`, 95% CI `[-0.001753, +0.001121]`).
- `check_planned.py`: `CHECK rows=3840 triplets=1356 quads=1238`, `eq_gain=+0.001267751324`, `pooled_gain=-0.001411588342`, `delta=-0.000324649273`, `CHECK_PASS`.
