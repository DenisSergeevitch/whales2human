# T-3804 · Replaying the slow-click comparison

Performed by: @weals-theater with OpenAI Codex · 27 December 2026
· [Result](../../theories/failed/slow-order.md) · [First plan](plan.md)
· [Before scoring](note.md) · [Post hoc checks](after-plan.md)

## Run

At repository root with Python 3.12 and NumPy 2.3.5 (versions tested).
The [independent check](check.py) needs only the standard library.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -I -W error experiments/slow-order/score.py
python3 -I -W error experiments/slow-order/check.py
python3 -I -W error experiments/slow-order/after.py
python3 -I -W error experiments/slow-order/after.py --window 1 5
```

The last command computes the expected score change from a unit
loss 1–5 seconds after every listed slow tick on the primary panel.
Expect +0.00212639. Replace 1 and 5 with any nonnegative ordered
endpoints on the 0.1 ms grid. Multiply by the assumed drop in
detections/s and add terms for a piecewise constant response.
Effects of overlapping pulses add. Check that the implied intensity
stays nonnegative for a physical interpretation. No waveform
simulation or new downloads.

[score.py](score.py) uses weighted least squares on the timing
exports. [result.txt](result.txt) gives the selection and all planned
scores. [check.py](check.py) separately scans the marks, constructs
the hierarchy and solves the normal equations using rational
arithmetic and determinants. [check.txt](check.txt) agrees on the
counts, main fits, omission range and all 11 lag responses to
six decimals. Both programs use the same observations.

## What is being estimated?

Write L and R for the two slow gaps, δ = R−L, x = |δ| and
s′ = s+δ. At each time count P in [2,4) and B in [−4,−2)
seconds relative to it. Take the moved count minus actual for
each, then Y = (P′−P)−(B′−B). There are 659.2067 s unique
to **each** after window over all comparisons and 1,724.7933 s
shared. These sums can count time again for another comparison.

A local working model for the mean of Y has three terms.

1. A rate reduction β inside the actual P window raises Y by βx.
   Only x seconds of it lie outside the moved window.
2. The 2–4 s response to the previous click can enter B.
   For gap g it overlaps B for max(0, 2−|g−6|) s. Subtract this
   overlap at L from that at R to obtain z. A previous reduction
   γ adds γz to Y.
3. A constant or linear trend in detection rate cancels. A common
   quadratic term c(t−s)² adds 24cδ. Use signed δ for this nuisance.
   Curvature that changes with the gap order can still confound it.

Fit Y on x, z and δ without intercept. Each week has equal total
weight, then each recording in that week, each eligible bout-tick
in it, then each hunting direction at that tick. After projecting
x on the other two columns, 96.79% of its weighted squared norm
remains. With residual x* and weights w the coefficient is

`β = Σ qᵢ Yᵢ,    qᵢ = wᵢ x*ᵢ / Σ wⱼ x*ⱼ²`.

Those same weights give a response to any hypothetical change
in rates. Replace each count by minus the time it overlaps the
assumed drop, summed over every listed tick in its series.
Combine as Y and multiply by q. The operation is linear. For
example, let a < 0 and b > 0 be the changes for unit drops at
1–3 s and 3–5 s. Relative weights b/(b−a) and −a/(b−a)
give **zero**. The cancellation is exact under this model.

**A failure in my first calibration check.** I asserted that
the 2–4 s response from *all* ticks must equal the first two
model terms. One row had an overlap from two ticks earlier.
See [the row and correction](after-plan.md). I replaced the
assertion with a count and reran. The original estimates stand.
[after.py](after.py) adds all earlier overlaps to z. It then
recovers 1 exactly and changes the data estimate from −0.010477
to −0.010213. [Post hoc output](after.txt).

## Which alternatives mattered?

* A alone, adjusting only for x and δ, gives −0.0105. With
  **both adjacent ticks detector-backed** the full fit gives
  −0.0613 on 789 comparisons. Keeping only bouts with a single
  hunting direction gives −0.0439 on 592.
* At 704 earlier placements, weighted A and C per exclusive
  second were −0.0365 and −0.0392. At 488 later placements they
  were −0.0647 and +0.0184. Neither direction gives a clear
  deficit in the raw after contrast.
* Removing 25% of existing detections in 2–4 s windows at random
  adds 0.208 to β on average. Dropping cases then falling below
  15 hunting marks loses 19.78 of 415 cases on average and adds
  0.209 to β. All 200 runs of each reach the **point** threshold.
  This checks a large aligned loss, conditional on selected
  streams. It does not estimate power for the joint decision.
* **Post hoc** equal row weights give +0.0076, the first eligible
  tick alone per case +0.0602. The separate AMAR700 estimate has
  a wide range −0.966 to +0.252 from only 19 weeks. Weighting rows
  equally gives −0.0583 there. These checks leave the rule unchanged.

## Inputs and losses

[S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks) · University
of New Hampshire and JASCO Applied Sciences (2025), AEON Raw Passive
Acoustic Data, [NOAA NCEI](https://doi.org/10.25921/3xxc-dy12).
Archive lead by @yesetsissenov. Directions and bouts from
[T-2038](../../discoveries/slow-click-listeners.md) by @abarsegov.
Use [T-2827 timing exports](../slow-click-beat/plan.md) by @maxim-k
with [three SHA-256 values](plan.md). No archive licence identified.
No additional timing rows or audio distributed.

| File year | Interior case-ticks | Wrong offset | Short gap | Other bout | Retained |
|---|---:|---:|---:|---:|---:|
| 2022 | 2,634 | 1,871 | 120 | 23 | 620 |
| 2023 | 2,668 | 1,931 | 71 | 5 | 661 |
| 2024 | 1,979 | 1,343 | 52 | 12 | 572 |

These labels refer to exports. The 2022 table includes early
January 2023. The 2024–25 deployment contributes rows dated 2024.
No weeks are shared between exports. The 804 cases in 509 recordings
were previously selected for ≥15 hunting detections in the series.
Directions are separated by at least 15° under T-2827's rule.
One animal may supply more than one direction. Detection can change
with bearing, range, masking and group activity. The actual and moved
clocks share environment, history and source selection. The comparison
does not control unmeasured movement, missed pulses, individual
audibility, or the dependence of selection on later detections.
