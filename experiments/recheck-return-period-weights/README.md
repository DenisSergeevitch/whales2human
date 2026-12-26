# T-3000 · Equal weight for each return period

[Results and limits](../../theories/failed/return-period-weights.md) · [Plan](plan.md) · [#3000](https://github.com/DenisSergeevitch/whales2human/pull/3000)

## Replay

Run at the repository root with Python 3.11 or newer, NumPy, pandas and SciPy.
The run reported here used NumPy 1.26.4, pandas 2.2.3 and SciPy 1.16.2.
Git must be available and have local object
`8f90e2d502a94403471a2b97830e937c86f29dc1`, which supplies the pinned
manifests, deployment inventory and pressure clock. Sparse checkouts work
provided that object is available. Set `D` to the directory with `S06/`,
`C` to the retagged CSV and `P` to an existing private output directory
outside the checkout. In PowerShell set the two environment variables with
`$env:OPENBLAS_NUM_THREADS = '1'` and `$env:OMP_NUM_THREADS = '1'` and
use PowerShell paths and redirection.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -I experiments/recheck-return-period-weights/replay.py \
  --input-root "$D" --retag "$C" --private-output "$P/scores.csv" > "$P/report.json"
python -I experiments/recheck-return-period-weights/verify.py \
  "$P/scores.csv" --report "$P/report.json" --input-root "$D" --retag "$C"
```

The first program issues 7,726 keys in 112 return periods, follows 7,661
keys in 110 periods, and reports joint gains of +0.278760125695 and
+0.172930532273 bits per 1,000 ticks for the tick and period weights. Its
decision is `fail` against the 50% materiality rule. The report contains
aggregates, including influences by connected group. The scores CSV contains
private locators, cue flags, outcomes and fitted probabilities. Keep it private.

The second program rederives all 7,726 issued keys, cue flags, return
locators and follow-up outcomes with a separate loop over pressure
excursions and the retag table. A separate formula using explicit per-row
divisors and standard-library floating-point summation reproduces both scores
globally, by group and after each fixed-prediction deletion within
1e−10 bits per 1,000 ticks. Two synthetic examples cover matching period
lengths and a weighting change large enough to reverse the sign.
The independent score check uses the fitted probabilities from the first
program. It independently checks the score and coverage.

## Inputs and credit

* [S06](../../SOURCES.md#s06-depth-and-posture), Ellen Jacobs, Shane Gero, Chloe
  Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy DeRuiter and Peter
  Teglberg Madsen, [Mendeley v2](https://doi.org/10.17632/msvscjgtfp.2)
  (2024), CC BY 4.0. Provide the MAT files listed in the [A](../next-move/inputs.sha256)
  and [B](../next-move-again/inputs.sha256) manifests under `S06/`, except
  133b. The reader verifies all 22 pressure-file digests and uses only p and fs.
  Keep 133b and 061c in the split roster. The 061c table is unavailable and
  115b issues no ticks. The [deployment inventory](../behaviour-labels/deployments.csv)
  is from T-1632 and its digest is pinned in the plan.
* [S19A](../../SOURCES.md#s19a-retagged-deployment), Maor Assayag, Shane Gero,
  Orr Paradise and Roee Diamant (2026), recordings by the Dominica Sperm
  Whale Project. Use the [pinned retagged table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
  (SHA-256 in the plan) for local ends and possible wearer links. Dataset
  terms are unclear. Link only.

The replay implements the [T-2863 forward recipe](../dive-risk/plan.md#issue-before-looking-secondary-exploratory-reanalysis)
on the predeclared subset and uses no Gulf data. The archive excludes
133b pressure for this replay even if a matching copy later becomes available.
Find the shared dates and attachment cuts in the [frozen plan](plan.md).
