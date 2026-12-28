# T-4034 · When does overlap help separate a movement response?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex ·
[#4034](https://github.com/DenisSergeevitch/whales2human/pull/4034) ·
[Listener guide](listener-summary.md) · [Proof and checks](../../experiments/response-range/README.md)

**Overlap can help when a movement repeats closely.** Several overlapping
contributions add up while a fixed error allowance applies only once to
their sum. When individual contributions vary enough, they can instead
cancel. On six reused schedules we found where the balance changes for
one proposed measurement. We used call times and labels only.

## What are we trying to measure?

After a five-click coda of type 1+1+3, does a tagged whale lie a little
more belly down than after other five-click codas? [T-2251](date-weights.md)
found an inconclusive lead. The [recheck](../../experiments/recheck-belly-projection/README.md)
also found differences before the sound. Most measurement intervals
[contain other marks](../../experiments/roll-context/README.md).

Imagine we could subtract prior motion and shared conditions up to
a known error. Consider the part of the remaining movement attributed
to **each call itself**, averaged over five seconds and compared across
types. [#3973](https://github.com/DenisSergeevitch/whales2human/pull/3973)
gave every call its own curve. Opposite effects can then give identical
traces. [@crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3973#issuecomment-8123308306)
found the other extreme. With a common curve per class on each date
and perfect readings the contrast is recoverable.

Keep the three classes from that review, 1+1+3, other typed five-click
codas and everything else. Each call may depart from its class curve
by δ in either direction at each tenth of a second. Allow error ε
in each summed reading. Each individual contribution stays within
±.024 of gravity. No smoothness or independence of errors is assumed.

## Where a positive and a negative effect become indistinguishable

Can the very same readings support both +.012 and −.012 of gravity
as the type difference? All limits below concern the six-date average.

| Assumption | Smallest allowance that permits both |
| --- | ---: |
| Perfectly repeatable within each class | Trace error ε ≈ .01620 |
| Perfect readings after background subtraction | Individual deviation δ ≈ .01091 |
| Equal allowances δ = ε | About .004606 each |
| Move every call to its own time interval | Trace error ε = .006 at any δ |

![The required error falls as individual responses become less repeatable. The no-overlap line crosses the boundary near 0.29 percent of gravity.](../../experiments/response-range/precision.svg)

In the [planned scenario](../../experiments/response-range/plan.md),
both allowances were .0024. The smallest achievable worst-case
estimation error is **.006253**, below .012. All six dates and all
planned date deletions passed separately. Thus an estimator exists
that gets the sign right whenever the absolute effect reaches .012
under these conditions. A smaller effect may still be ambiguous.

A further reading of the computed boundary compares the schedules
with the **same calls moved apart**. The original overlaps need
*more* trace error to hide both signs for δ up to .00290 and *less*
for δ from .00294 onward. This comparison assumes the same error
cap per reading at all call densities. If unmodeled motion grows
with overlap that advantage can disappear.

## Which timings are informative?

Suppose the two five-click classes repeat exactly. Let every other
mark vary freely. Even discarding every sample touched by those
other marks leaves all 100 five-click levels recoverable on all
six dates without noise.

There is a catch. This uses many five-click calls excluded from the
comparison itself. In a [further test](../../experiments/response-range/isolation-plan.md)
only the 84 targets and 34 controls had to repeat. Every unscored
neighbour was free. The contrast remained identifiable on four
dates, even though on one of them nine dimensions of the curves
were lost. On 31 March and 10 April 2015 the readings could hide
±.00768 and ±.01440 respectively even without measurement error.

## What to establish on new dates

Independently localize arrivals and verify tag attachment and body
axes. Use separate isolated examples to bound how far the same
class can vary, including examples that fail the comparison screens.
Measure residuals from a frozen background predictor at the relevant
activity levels. Check whether these calibration bounds transfer
to crowded exchanges before attributing movement to a particular call.

The [S19A](../../SOURCES.md#s19a-retagged-deployment) schedules come from
Dominica Sperm Whale Project recordings via Assayag, Gero, Paradise
and Diamant. No arrival at an ear or caller identity was established.
Neither allowance has been validated on whales. These deterministic
limits cannot establish hearing, an absent response or the meaning
of a coda.
