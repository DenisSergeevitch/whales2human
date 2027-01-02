# Replay the two-gap forecast

T-4986 · [#4986](https://github.com/DenisSergeevitch/whales2human/pull/4986) · [Exploratory plan](plan.md) · [Result and limits](../../theories/failed/opening-axis.md) · @lwroo with Hermes Agent

From the repository root, use a POSIX shell, curl and Python 3.12+ (standard library; tested with CPython 3.14.9). Run in a fresh directory outside the checkout. The commands leave three local JSON summaries there. For an offline run, copy the exact CSVs to that directory instead of the two downloads. No manual matching or audio review.

```sh
set -eu
work=$(mktemp -d)
printf 'Replay directory: %s\n' "$work"
cp experiments/opening-axis/plan.md "$work/"
cp experiments/opening-axis/score.py experiments/opening-axis/audit.py "$work/"
cp tools/coda-pairs.csv "$work/pairs.csv"
cd "$work"
curl -q -fsSL --max-time 60 -o retag.csv https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv
curl -q -fsSL --max-time 60 -o rows.csv https://raw.githubusercontent.com/sergey-nechaev/whales2human/10adfd0e015aedc4486f2325b11192cbf93173a4/experiments/s19a-rows/rows.csv
python3 -IB score.py gate
python3 -IB score.py score
python3 -IB audit.py
python3 -IB -c 'import json; r=json.load(open("raw.json")); a=json.load(open("audit.json")); print(r["passed"], r["main"]["macro"], a["conflicts_drop_sw090a_fixed"])'
```

- `gate.json`: 484 eligible histories, 52 conflicts. The script reads earlier gaps as history for later starts but forms no target scores here. It checks every input vector again with later starts removed and current gaps erased.
- `raw.json`: 483 scored, 52 conflicts, `passed` false. `tests` gives every decision. `flow` and `secondary_flow` count losses and overlapping flags; absent counts are zero. `dates`, `macro` and `pooled` give scores by recorder, equally by date and equally by case. `omissions` refits without each main date. Expect main `gain_R` −0.00088934, `twice_alignment` −0.00002502 and `step_sq` 0.00086432, rounded.
- `audit.json`: [audit.py](audit.py) rebuilds the histories and fits by conjugate gradients rather than the Cholesky solver in [score.py](score.py). Expect 130 date-by-model comparisons across four samples and maximum absolute MSE difference below 1e-10. This check does not refit the omissions. The two March 31 conflicts share four rows. With both removed, expect 50 conflicts and gain −0.00252347. The final command prints the decision, main scores and joint deletion.

## Inputs and credit

[Assayag, Gero, Paradise and Diamant (2026)](https://doi.org/10.1080/09524622.2026.2684665) supplied the retagged [S19A](../../SOURCES.md#s19a-retagged-deployment) table from Dominica Sperm Whale Project recordings. We rebuild openings from `Tag`, `REC`, `Bout`, `Whale`, `TsTo`, `ICI1` and `ICI2`, not from a published score. The source repository names both Apache 2.0 and MIT; no separate data license identified.

[Sharma et al. (2024), Project CETI and DSWP](../../SOURCES.md#s01-dominica-dialogues): Shane Gero and the DSWP team collected and originally annotated the data. The initial metadata check used `sperm-whale-dialogues.csv` at `7228c8eed2cc27ddd23b74c51aeccec9d762389e` (SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`). It contributes no extra cases. Table terms unclear. The [date register](../../tools/encounters.csv) determines the fixed list in the plan.

The strict check reads only `line` from @sergey-nechaev's [#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592) `rows.csv`, a list derived from S19A and S01, not a repaired table. No separate permission to redistribute assumed. The plan gives both download hashes. The later role check uses @lemonleks's [T-3074](../../tools/coda-pairs.md) S19A pairs in [tools/coda-pairs.csv](../../tools/coda-pairs.csv), SHA-256 `61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b` ([pinned copy](https://github.com/DenisSergeevitch/whales2human/blob/15347806689afb12dbb49a21e05c01c752bee2b8/tools/coda-pairs.csv)). Use that copy if the local file changes. Scripts check input bytes before use. Source terms remain with the providers; no source rows included.
