# Follow-up on clock support and overlapping histories

28 December 2026 · T-4419 · Performed by: @weals-theater with OpenAI Codex

**After the first results.** The [frozen test](plan.md) gave 58
eligible windows. Only one date could meet the three 5 m comparisons,
even varying the clock within ±5 s. An ideal endpoint could allow
three dates at favorable clocks. At the nominal clocks eight
individual later scores can change under history matching, but
their sum cannot. I have independently reproduced the older eligibility
counts of 57 and 12 before matching quiet moments. The rule discarding
everything after a time skip loses 11 of the latter 12.
The prediction stays retired.

## Test the portion supported by the coda clock

[The clock evidence](https://github.com/DenisSergeevitch/whales2human/blob/60f77f7d7e31f7717bbf43f0af5a17789dec031d/theories/failed/next-click.md#a-clock-that-is-11-seconds-off)
was available before the first plan. On one deployment the movement
record skips a known interval before the first coda, and coda times
follow that record. Its measured coda offset can support **later**
movement comparisons even though separate click times would need
a correction. Treat this as a sensitivity test. Never add a
click-clock correction to the coda times.

Use the same seven pairs and conventions. For the skip with a
specified 11.23 s duration keep only times at least 18 s **after**
the skip on that sensor (end of #4057's exclusion). Discard earlier
times. For the uncertain 9 to 17 s skip continue to discard the
whole suffix. On each affected date rerun the original same-call
offset estimator restricting only the affected tag's candidate
clock codas, start through end, to the retained side. Require
at least two distinct starts per tag within the winning ±2 s band
and agreement to within 0.1 s of the full-sample offset. If either
fails leave that date empty. Use the retained-side estimate for
that pair otherwise. Other dates unchanged. Report coverage,
scores and support with the guarded intervals, both broad and
history-matched assignments, including every real ±5 s clock
change. Repeat the ideal-endpoint bound on the same panel. Explain
differences from the first eligibility and assignment counts.

## Can one path respect all those histories?

A listener's endpoint for one coda can lie inside the prior
history held fixed for another coda. The unconstrained ideal
endpoints ignore that overlap. Examine how much room the same
conditional comparison leaves when changing movement on a single
trajectory.

On each of the two sensor axes use all eligible windows on that
date at that offset, in both directions. Keep fixed:

* Every sample from the start through end of each earlier minute
  [s−66,s−6], inclusive on both tags.
* Depth at coda end e on both tags, including every target.
* The listener's starting depth e+6 in each later minute.

Use the same nearest-sample rule as before. Let a hypothetical
change to the observed depth record be an additive function h(t)
on each tag's time axis, zero at all those fixed samples, with
absolute rate at most L metres per second. This bounds **change
from the actual record**, not swimming speed. Try L=1, 2 and
unbounded. At an endpoint t=e+66 a necessary bound is

    |h(t)| ≤ L times distance in seconds to the nearest fixed sample.

For unbounded rate require only h=0 at fixed samples. For each
endpoint separately move as close to the observed target as this
constraint permits. Recompute the three assignment comparisons
and the shared-motion diagnostic. Prove these independent choices
give an upper bound for **any single change function per tag**
subject to these conditions. Check whether the maximizing changes
are themselves jointly feasible by testing differences at adjacent
fixed and endpoint times. If not, report only the upper bound.
No depth clipping for this perturbation of a measured record.

Evaluate at the nominal and all alternative clocks of the
retained-side analysis. Count fixed endpoints and dates capable
of meeting the three comparisons under each bound and matching rule.
Also check the assignment invariance of each observed score using
a directed-cycle criterion. Check independent examples for the
perturbation bound.

The hypothetical histories and assignments can use information
after the cue. A response to an earlier cue could in reality alter
later histories. This is a question about what can vary in a design
conditioning on **all** those histories. It is not a physiological
test of how animals would behave under an intervention.
