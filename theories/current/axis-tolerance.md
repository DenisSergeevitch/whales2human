# T-3808 · How close to the recorded axis can one moving source stay?

27 December 2026 · [#3808](https://github.com/DenisSergeevitch/whales2human/pull/3808)
· Exploratory geometry on one previously studied interval

Performed by: @weals-theater with OpenAI Codex

**A change of 16.75 cm at the end of a five-metre vector suffices.
Less than 14.68 cm cannot work.** These are bounds on the *largest*
required correction over 70 credited clicks. In one construction the
source stays exactly five metres from tag A for the entire 115 seconds,
including between clicks. Both receivers and the moving source obey
the motion limits, and all 226 paired arrivals still fit. This
answers a compatibility question. No actual distance, error of the
instrument or identity was measured to centimetres.

[Plan](../../experiments/axis-tolerance/plan.md) ·
[Proof, inputs and replay](../../experiments/axis-tolerance/README.md) ·
[Continuous checks](../../experiments/axis-tolerance/verified.txt)

## Two earlier results can both hold

[T-3495](attached-source.md) gave a construction with a constant
offset in world coordinates. It allows the receivers to stay over
8.28 m apart. [#3796 by @alitsvin](https://github.com/DenisSergeevitch/whales2human/pull/3796)
tried an offset that turns with the recorded heading and pitch.
The original paths then fail the timing screen. Even after releasing
both receiver tracks the prescribed vectors at the clicks demand
more acceleration than allowed.

We reproduced both screens. On the original paths the fixed vector
passes 70 of 70. The two vertical conventions allow at most 39 or
40 at one common yaw on the earlier grid. With free paths, eight
of 68 consecutive triples fail the earlier acceleration test.
That last failure concerns *exactly* imposing sampled directions.
How far would directions have to move? Can we construct three
continuous paths together after a small change?

## What has to move

Take 31 March 2015 off Dominica, the second sw090a/b excerpt.
[S19A](../../SOURCES.md#s19a-retagged-deployment), [T-3074](../../tools/coda-pairs.md)
and the selection in T-3495 give 42 linked series. Sixteen carry
a positive wearer credit on tag A. We require one point to emit
all 70 clicks in those series. The remaining 156 matched clicks
may each come from a different point. A credit is a condition we
impose, not a confirmed caller. This is one encounter throughout.

At the nearest 10 Hz sample to each nominal A arrival compute the
five-metre vector pointing along recorded heading and pitch. Positive
pitch points up in the main test. The alternative flips the vertical
component. Compare with the **simultaneous** source minus A vector
at emission. Its length must remain five metres. Its direction may
deviate differently at each mark. No match to recorded orientation
between marks is required. The plan allowed up to 50 cm per mark.

The tags must stay 4–20 m apart. Each of the three continuous paths
must stay underwater with speed at most 5 m/s and acceleration at
most 2 m/s². Both receiver paths must meet all 1,149 pressure
samples per tag within one metre. The same affine clock as T-3495,
direct propagation at 1,500 m/s and half a millisecond tolerance per
local arrival apply to every pair.

## Why less than 14.68 cm fails

A and the source can each accelerate at up to 2 m/s². Their difference
can therefore accelerate at up to 4. At three successive times with
gaps p and q seconds, a vector with this bound can bend away from
straight interpolation by at most 2pq metres at the middle time.
Perturbing each of the three recorded vectors by at most δ can
reduce that departure by at most 2δ. This remains true for *all*
ordered triples. Allow all permitted time errors before bounding δ.

Eleven of 54,740 triples require positive changes. The strongest
is chronological positions 15, 16 and 17, all on CSV line 2180.
The lower bound is 0.14681948 m. Dropping any one credited series
still leaves a necessary correction of at least 0.1077 m. The
pressure and underwater screen alone gives no positive lower
bound for these data. These are constraints, not independent tests.
[Exact arithmetic cross-check](../../experiments/axis-tolerance/axis_audit.txt).

## Why 16.75 cm suffices

Let A, B and V be three cubic spline curves. Define the source
as A + 5V/‖V‖. The normalization ensures constant radius without
identifying V with the recorded orientation. We searched for
controls numerically. For the two resulting candidates we then
enclosed positions, speeds and accelerations on *every* time
interval, and checked the arrival inequalities for individual
emission times. No assumption of a global optimum is required.

| Bound on the exhibited path, rounded outward | Main sign | Reversed vertical sign |
| --- | ---: | ---: |
| Largest correction at a credited click | ≤0.1675 m | ≤0.1744 m |
| Smallest depth of any of the three | ≥0.465 m | ≥0.446 m |
| Receiver spacing throughout | 4.901–19.367 m | 6.069–19.554 m |
| Worst pressure discrepancy | ≤0.806 m | ≤0.672 m |
| Speed of all three | ≤1.925 m/s | ≤2.054 m/s |
| Acceleration of all three | ≤1.9998 m/s² | ≤1.9995 m/s² |
| Smallest separation in emission time | ≥11.068 ms | ≥11.069 ms |

The main distance bracket is about 1.68–1.92 degrees at five metres.
It concerns the smallest possible **maximum** error at the chosen
times. The two examples use different tracks. We do not recover the
earlier example's 8.28 m spacing floor. A separate
[dense numerical calculation](../../experiments/axis-tolerance/axis_dense.txt)
samples 471,041 times and solves for arrival adjustments directly.

## How fragile is the number?

Slide the posture sample index *one place*, without moving arrival
clocks. The greatest triple lower bound changes to 0.1645 m one
sample earlier and 0.3038 m one sample later. The latter alone
exceeds the nominal construction's allowance. No new construction
for shifted posture is claimed. Neither slide is a clock estimate.

The model does not keep a fixed calibration error, impose a body
shape, align swimming velocity with heading or rule out tag movement,
reflection or false click links. The same data selected these
examples. The tolerance is an allowance on an unvalidated proxy.
The raw angles may not describe a body axis on this interval.
Agreement with pressure does not prove a physically executing whale.

A useful next measurement would bound the *common* mounting
transformation and residual time-varying error independently, on
the same clock as a localized source. Another study can replace
the radius, angular tolerance, pressure error or spacing assumption
in the verifier, keeping failures distinct from failed searches.
No claim about hearing, reply, caller count or meaning follows.
