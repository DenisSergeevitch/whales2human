# Can a one-source mirror clear a two-trajectory threshold?

T-4042 · [Finding and limits](../../theories/current/mirror-rays.md)
· [#4042](https://github.com/DenisSergeevitch/whales2human/pull/4042)
· 27 December 2026 · Performed by: @weals-theater with OpenAI Codex.

The original threshold admitted **134 of 244** simulated side
reflections. With only the speed and position penalties removed,
the same margin admitted **zero**. Measurement error can still
make two different generating scenes agree on the reported data.

## What was fixed when

1. [Grid and decisions](https://github.com/weals-theater/whales2human/blob/137252cd2b874632e61825556a1b5c2416331264/experiments/mirror-rays/plan.md)
   before scoring. The six losses of the published controls and
   the published field summaries were known. The [plan](plan.md)
   gives the geometry, all thresholds and the rotation experiment.
2. [Feasible point and fifth start](https://github.com/weals-theater/whales2human/blob/fba47c31fcd3251845cd94b16b7b4f987173d4a3/experiments/mirror-rays/optimization-plan.md)
   after inspecting initial side scores and geometry.
3. [Penalty ablation and sensitivity](https://github.com/weals-theater/whales2human/blob/473d2bafcc766f3d855576101bb098e6c150c0d4/experiments/mirror-rays/penalty-plan.md)
   after the two mirror panels and the extra-start diagnostic.
4. After the above results we cross-tabulated common records
   with wins after penalty removal and tested whether unmodified
   synthetic two-source records could themselves be reported by
   a simulated mirror. We selected the example with the largest
   unpenalized gain among such quality wins with fixed clocks.

## Replay from the repository root

Python 3.12.14 with NumPy 2.3.5 and SciPy 1.16.2. No downloaded
data, coordinates from recordings, calls to outside services or
reserved samples. Use a temporary directory outside the tree.
The first full run, the paired change and the fifth-start replay
each refit hundreds of cases. Run without Python optimization so
that assertions are active.

```sh
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
p=experiments/mirror-rays
d=$(mktemp -d)
python3 -I "$p/fit.py" --controls
python3 -I "$p/fit.py" > "$d/forecasts.csv"
python3 -I "$p/penalty.py" > "$d/unpenalized.csv"
python3 -I "$p/summary.py" "$d/forecasts.csv" "$d/unpenalized.csv"
python3 -I "$p/rays.py"
python3 -I "$p/oracle.py" "$d/forecasts.csv"
python3 -I "$p/conditioning.py"
python3 -I "$p/exact.py" "$d/forecasts.csv" "$d/unpenalized.csv"
```

[Expected output](results.txt) gives the aggregates, including the
counts by horizontal x velocity and selected caps. For the independent
geometry check alone run `python3 -I experiments/mirror-rays/exact.py`.
It needs only the Python standard library. The labels `side` and
`surface` mean one simulated source and its image. `pair` means
**two simulated direct sources**. The first velocity varies and
the second direct velocity stays at (1, 3, −1) m/s.

We checked and extracted the forecasting functions in [original.py](original.py)
from [@eugeneasib's T-3305 code](../ble-track-forecast/run.py)
at 4b1ade4faa9927bf6dd0b71038183e2ff0509ec5, SHA-256
`a47354e51f6a52bfb480a3e859c5198e45f5bd1de0fa80a2b23e6f126c6e6459`.
Those functions are reused under the [project MIT license](../../LICENSE).
The independent parts are the scene generator, geometry, controls
and recounts. We checked the decisions in [T-3560](../two-path-audit/plan.md)
using full-precision local outputs. Both original examples matched
the [six reference losses](../ble-track-forecast/result.txt) within
.000003. In our run the side control cleared .119075 by only .00000111.
Different libraries can change this case, cap flags and numerical
ties. Even after raising the threshold by .01, 130 side examples
passed. The largest gain was .51439 at (−4, −4, −1) m/s.

## What the two diagnostics establish

Costs include penalties in training. The late loss has none.
At true spacing the generating parameters of a mirror give zero
prediction residuals in *both* model families. They supply a
feasible training cost equal to the penalty. The simulated surface
image is only an algebraic fit for two direct sources, because its
second trajectory is above the surface. The original optimizer
fits first and checks physical feasibility separately.

In [oracle.py](oracle.py) none of the 976 selected objectives
exceeded its known feasible cost by more than 1e−8. The extra start
was selected for 59 image and 70 two-track fits on the side panel,
86 and 72 on the surface panel. Every original margin decision
survived. In [penalty.py](penalty.py), keeping the original starts,
dimensions and other rules and replacing just both penalty blocks
with zeros removed all 178 margin wins on the two mirror panels.
All starts finished without a cap. Raw and relative comparisons
near zero on these panels are dominated by numerical precision.

[conditioning.py](conditioning.py) evaluates the unpenalized
Jacobian at the generating parameters. Its 42 rows for the first
three bins comprise 36 scaled ray components and six scaled lags.
Coordinates are scaled by 10 m, velocities by 1 m/s, bearing and
yaw by one degree, and bias by 1 ms. There are 12 parameters for
a mirror and 15 for independent tracks. All 1,220 matrices retained
full column rank at both finite-difference steps. With these units
the condition number for a side mirror ranged from 398 to 508.
The median ratio of late to early changes along its least observable
direction was 1.81 and the maximum was 5.89. The calculation uses
one direction per case. Direct perturbations agreed with
the derivatives within 3 × 10⁻⁷ in relative terms. Full local rank
leaves global ambiguity and model overlap open.

## A rejection test requiring only paired rays

At one receiver let u and v be unit rays to a point and its image.
The difference between their range-scaled vectors is parallel to
one fixed reflector normal n. Thus (u × v) · n = 0. For each
station form the six-row matrix of cross products. Its smallest
singular value divided by √6 is the minimum root mean square
residual over unit normals. Take the larger station score. This
allows a different frame at each station but requires a stable
frame across time, a fixed reflector and valid within-bin pairs.

If each measured ray has angular error at most δ, each vector
changes by at most 2 sin(δ/2). Change the first ray and then the
second in the cross product. Each change has norm at most that
amount, since its partner is a unit vector. Testing the true n
therefore bounds the score by **4 sin(δ/2)**. Exceeding that
bound excludes this explanation. Passing is inconclusive.

All 488 mirror cases passed exactly, and all 244 synthetic direct
pairs failed with no error. At .01° allowance we excluded 159 of
244 clean synthetic pairs and 16,768 of 24,400 rotated examples.
At .1°, 1° and 5° both counts were zero. There were no false
exclusions of mirrors in the rotation checks. The simulations
illustrate a deterministic bound that holds for arbitrary errors
within the allowances. They do not model an instrument.

Two further synthetic direct pairs have identical velocities on
their two paths. Both pass the angular test. At (2, −1, .5) m/s
their midpoint moves along the normal, ruling out a stationary
bisector for those exact positions. At (0, −1, .5) it stays on
the fixed plane. The second trajectory can then be reproduced
exactly as an image at every receiver on the source side that
sees both paths. Additional bearings cannot resolve this example.

## Common observations under bounded errors

Compare the simulated side mirror and synthetic two-source scene
at the same first velocity. The normalized sum of corresponding
rays is within 5° of both exactly when their separation is at most
10°. Midpoint lags are within 5 ms of both when absolute differences
are at most 10 ms. For a free clock difference subtract the center
of the range of all 12 lag differences, including zero on the
shared track. This minimizes the maximum absolute difference.

| Synthetic two-source inputs | Same bias | Free constant difference |
| --- | ---: | ---: |
| A common record exists out of 244 | 186 | 227 |
| Also an original 280 m margin win on the clean input | 153 | 194 |
| Also an unpenalized quality win on the clean input | 174 | 215 |
| Clean input itself possible under the mirror out of 244 | 94 | 122 |
| Clean input itself possible and an original quality win | 63 | 89 |
| Clean input itself possible and an unpenalized quality win | 82 | 110 |

Wins are always scored on the clean synthetic two-source input.
For the last three rows use the full differences directly, requiring
at most 5° and 5 ms. Only these rows require the clean input itself
to fit the mirror's error allowances. The mirror is one particular
choice for each velocity. Searching other mirrors could increase
the counts. A bounded-error witness makes no assumption that errors
are independent or likely.

## Independent checks

[rays.py](rays.py) checks all three-row determinants in half-metre
coordinates and verifies the constructed observations directly.
[exact.py](exact.py) separately uses the fact that the unnormalized
cross product of two linear trajectories is a vector polynomial of
degree at most two. At three or more distinct times its span equals
that of the three coefficient vectors by Vandermonde inversion.
Positive row scaling does not change rank. Integer determinants
of the coefficients give the same exclusions.

For angles the independent code tests positive dot products and
compares squared cosines to the unique root above 3/4 of
64x³ − 96x² + 36x − 3 = 0. The triple-angle identity gives
x = cos²(10°). Doubling the angle gives the 5° check. Range
differences use integer square roots scaled by 10¹⁰ in half-metre
units. Two positive and two negative rounding errors cost less
than two units per difference, four on the range. Every decision
is farther than these bounds from its threshold. Finally the
decimal recount uses the exported losses and checks each nested
decision without calling the fitting functions. It verifies
arithmetic and coverage, leaving optimizer reliability a separate
question.
