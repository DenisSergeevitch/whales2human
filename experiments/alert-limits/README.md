# Reproduce the #73 limits

[T-999 result](../../theories/failed/alert-limits.md) · [initial plan](plan.md)
· [contract table](contracts.md) · [separate conditional limits](limits.md)

**Input.** [S01](../../SOURCES.md#s01-dominica-dialogues) by Sharma,
Gero, Payne, Gruber, Rus, Torralba and Andreas, with DSWP and Project
CETI, revision 7228c8eed2cc27ddd23b74c51aeccec9d762389e. Use only
`sperm-whale-dialogues.csv` with SHA-256
`1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`.
See the source ledger for permissions. No other input file or manual steps. The [extra release screen](release.md)
uses the [W02](../dive.py) flags derived from [S06](../../SOURCES.md#s06-depth-and-posture).
The other ten protocols are read as
scoring rules only. No raw movement data or other PR code required.

From the repository root with S set to the external file path, Python
3.12.16 and NumPy 2.3.5. The decisive omission check uses the standard
library and rational arithmetic. Leave assertions enabled.

```sh
set -eu
P=experiments/alert-limits
O=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1
python3 -IB "$P/steps.py" "$S" "$O"
python3 -IB "$P/refit.py" "$S" "$O"
python3 -IB "$P/counterexample.py" "$S" "$O"
python3 -IB "$P/release.py" "$S"
python3 -IB "$P/conditions.py"
python3 -IB "$P/odds.py"
for name in dates fixed profiles witness synthetic
do
  diff -u "$P/$name.csv" "$O/$name.csv"
done
```

Expect 89 cases, .000371242 observed, .003065926 best at .10 after
refitting, three of 20,880 profiles above .005 with a free common
step, and zero positive solutions to the 061b omission, even with
468 assignments with linked histories recomputed. Last digits in the vectorized scan can depend
on the numerical library. The exact omission test is independent of
the scan. A separate reconstruction with SQL windows, rational
piecewise quadratics and integer coefficient sums agreed with the
primary IDs, scores and profile maxima. The second reconstruction
rechecked the 89 probabilities against the pinned parent output.
No external code is downloaded or executed by the replay.

## What changed after seeing results

1. [Scope extension](extension.md) checks two odds controls before
   solving the numerical odds envelope.
2. [Joint optimization](joint.md) follows preliminary separate step
   and daily-count checks. For fixed rates, a positive label adds
   twice the prediction change to the gain. Allocate positives in
   descending order of that change within each quota. [steps.py](steps.py)
   splits at every clipping point and every crossing of a linear
   displacement with a saturated one. Between them the best score
   is a concave quadratic. The last endpoint gives the constant tail.
3. [Refit](refit.md) keeps only date totals. For every allocation to
   the eight possible histories of each date, re-estimate the training
   history rate for every held-out row. The pooled training rate
   stays fixed because day totals are fixed. In each cell put positives
   first on alerts, which move up, then on nonalerts, which move down.
   Rows inside the same cell and alert class tie. This maximizes the
   gain at every step for this profile. [refit.py](refit.py) evaluates
   all breakpoints and vertices in batches, then verifies the three
   qualifying profiles exactly. The fourth highest is .00492733.
4. [Witness](witness.md) tries to realize a high-scoring profile by
   editing intervals in memory. [counterexample.py](counterexample.py)
   uses another tied choice within each cell to preserve the scored
   histories. Its 11 positive row IDs can differ from the equivalent
   example in [profiles.csv](profiles.csv). Rescale elapsed times
   inside each segment with rounding to 100 ns. Preserve first and
   last click times. Check issued and scored IDs anew.
5. [Deletion](omissions.md) and [linked histories](history.md) follow
   the first hypothetical rescue. A single required omission with no
   positive solution rules out the intersection, so no shift or
   majority screening of alternate assignments is necessary. Preserve
   those checks on the actual data and on the synthetic witness.
   For the reduced panel [steps.py](steps.py) independently checks
   every interval for strict negativity past zero, including the last
   saturated value. It also updates exact prior-change copies before
   refitting all 468 assignments.

## Output guide

- [dates.csv](dates.csv) gives held-out scores and day-wise hindsight
  optima on [0,.10], [0,1] and [0,infinity) in s, unit and free columns.
- [fixed.csv](fixed.csv) repeats the step optimization, quota bounds
  and joint fits with baseline rates frozen within each replay.
  `free_at_fixed` changes all answers without a count restriction.
- [profiles.csv](profiles.csv) gives a favorable representative of
  each qualifying refit profile. The lowest deletion maximum gives
  the omitted model its own choice of step.
- [witness.csv](witness.csv) gives the eight synthetic changes in ms
  and [synthetic.csv](synthetic.csv) gives all refit checks. These
  examples are artificial and do not correct an annotation.
