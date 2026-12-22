# Can the next click move away and the one after stay on schedule?

[T02](../current/array-pace.md) · @vezmenov · [#450](https://github.com/DenisSergeevitch/whales2human/pull/450)
· [Plan with decisions](../../experiments/repay-phase-plan.md)
· [Replay](../../experiments/README.md#return-to-schedule)

**Retire the phase correction.** On three April dates off Martinique,
repeating B’s latest interval gave **42.039 ms** error. Using A’s
rhythm to move B’s next click and undo the shift one interval
later gave **42.937 ms**. Both intervals got worse. Even allowing
the strongest possible fit of a monotone response to the same
phase signal, its saving on the scored April cases cannot exceed
**.013 ms** under the 10 ms cap. The target was .5 ms.

## Why change the endpoint?

In [#421](https://github.com/DenisSergeevitch/whales2human/pull/421)
@GusevV1987 found that no choice of the middle pulse could rescue
a median schedule on one BOMBYX example. Is the problem simply
the wrong endpoint? Test both that schedule and a second one
set by B's most recent gap. These dates are independent of BOMBYX
but already studied for a different one-gap forecast in
[#424](https://github.com/DenisSergeevitch/whales2human/pull/424).
Last was strong there. This is exploratory.

Use Laurent et al. [S424M](../../SOURCES.md#s424m-martinique),
supplement 11. Each ICI block beginning with a pulse spacing in
column F is a candidate train. Use times in H. Require the same
complete printed recording name, duration, date, observation and
cluster size. For instance, 20240424_11 has two durations, 315
and 120 s, with different observation numbers. Do not mix them.
The assignments used timing as well as sound. We cannot independently
establish two animals, direct arrivals or reception. These are
predictions of marks in other annotated trains on a recorder.

At B4 + 20 ms, take four clicks per train through B4. Neither
train may have another mark in the buffer. Require all three
gaps per train in [250, 1400] ms and within 20% of its median.
P and Q are B and A medians, L is B's last gap. Require A4 to
lead B4 by 5 ms to Q. Reject any cross-train history marks
within 2 ms and any three between-train delays spanning ≤5 ms.
Take the latest qualifying A4, skipping ties. Require three
seconds of nominal follow-up from B4.

Freeze both gaps at once. For center C predict (C+x, C−x) where

    x = 10 sin(2π (B4 + C − A4) / Q) ms.

A projected B click just after A moves later, just before moves
earlier. Primary C = L. Compare C = P, both centers unchanged,
the opposite shift around L, keeping the shift on the second
gap too, and applying the same rule to B alone (A4 = B4, Q = P,
C = L). Score the first two subsequent B gaps Y and Z. Neither
can be replaced. Missing marks, gaps outside [150, 1500] ms and
returns within 2 ms of another train are unresolved.

## What was scored

| 2024 | Starts | Incomplete key | Edge | B history or buffer | No unique A | Missing | Outside | Disputed | Scored |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Feb and Mar | 1555 | 0 | 0 | 380 | 570 | 13 | 31 | 0 | 561 |
| April | 3602 | 456 | 205 | 642 | 864 | 17 | 69 | 14 | 1335 |

No forecasts on 1 February or 21 March. There are 22 ordered
block pairs with scores in March and 34 in April. Mean absolute
error per gap in ms, averaging the two per case, then cases
within each date. Give contributing dates equal weight.

| Date | Issues | Scores | Unique target rows | Wins / ties / losses vs L | L | Move from L | P | Move from P |
| --- | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: |
| Mar 8 | 205 | 188 | 212 | 24 / 122 / 42 | 32.943 | 33.393 | 34.951 | 35.311 |
| Mar 28 | 400 | 373 | 426 | 35 / 259 / 79 | 53.247 | 53.922 | 59.399 | 59.941 |
| Apr 9 | 683 | 634 | 731 | 58 / 374 / 202 | 31.195 | 32.411 | 34.910 | 35.914 |
| Apr 15 | 142 | 126 | 156 | 11 / 87 / 28 | 55.191 | 55.707 | 58.943 | 59.359 |
| Apr 24 | 610 | 575 | 659 | 67 / 340 / 168 | 39.732 | 40.693 | 43.066 | 43.710 |

On 9 April A ends its history at worksheet row 3360. At B row
3221, L = 442.886 ms. The rule moves the next click 9.965 ms
earlier, but row 3222 arrives 467.073 ms later. The following
gap is 441.059 ms. Both corrections hurt. Ties are common
because if both gaps fall above or below the full L ± 10 ms
band the errors cancel exactly. This alone forces 284 March and
514 April ties. A 5 ms late mark of B5 alone on a perfectly
regular 500 ms clock produces 505 then 495 ms. A 5 ms correction
would look perfect despite no change in underlying production.

| Comparison | Mar | Apr |
| --- | ---: | ---: |
| Last twice | 43.095 | 42.039 |
| Primary | 43.657 | 42.937 |
| P twice | 47.175 | 45.640 |
| Move from P | 47.626 | 46.328 |
| Reverse | 44.003 | 43.017 |
| Sustained | 44.380 | 42.858 |
| B alone, phase based on L/P | 42.952 | 41.924 |
| First gap, L → primary | 36.331 → 37.528 | 36.108 → 37.125 |
| Second gap, L → primary | 49.860 → 49.787 | 47.971 → 48.749 |

Every April date clears 20 cases and loses. Removing any one
leaves .738 to 1.089 ms harm. Rotating x within ordered block
pairs 999 times, including possible zero shifts, gave upper tails
.075 then .422 with one pseudocount. Trends can survive rotation.
There are only three April dates. A small gain for B's own
phase uses no other animal and is below the decision threshold.

The 395 April cases with unambiguous metadata and matching IPI
means give 48.461 → 49.270. None from 24 April survive. We
drop whole names with conflicting keys or marks past duration
and require each pulse spacing to match a same-name mean to
.01 ms. With both IPIs ≥2 ms and separated by ≥.5 ms, 735
cases give 39.930 → 41.003. These checks use whole recordings.
Forward and backward scans requiring ten unused worksheet rows
per prediction retain 152 and 164, giving 59.052 → 59.944
and 44.378 → 45.165. This still reuses encounters.

## What the endpoint alone rules out

From #421, any opposite changes around C have mean absolute
error at least |Y+Z−2C|/2. With a 10 ms cap the sharp minimum
is the larger of that and |Y−Z|/2 − 10. We verified these
by minimizing at the boundaries and the two exact-hit shifts.

| Best possible error knowing each outcome | Mar | Apr |
| --- | ---: | ---: |
| Endpoint 2P, arbitrary shift | 44.979 | 44.150 |
| Endpoint 2P, capped | 45.863 | 44.609 |
| Endpoint 2L, arbitrary shift | 40.868 | 40.360 |
| Endpoint 2L, capped | 41.903 | 40.927 |

Even with unrestricted corrections to individual scored cases,
the P endpoint loses on all five dates. Under the cap an unresolved
case could save at most max(|P−L|, 10) vs L by the triangle
inequality. Grant all of that and P still loses .645 ms in March
and .999 in April over all issues. The primary L forecast can
only gain or lose |x| at most per unresolved case. Its all-issue
saving lies in [−.912, −.129] then [−1.354, −.308] ms. These
are bounds on forecast differences, conditional on both targets
existing. No missing label is scored as silence.

## Can any weaker shift work?

After March we added a common multiplier in [0,1] chosen with
perfect hindsight. The optimum was .1014 for March (saving
.00975 ms) and zero for April. A weighted median of exact-hit
multipliers agrees with checking kinks. If each April case can
choose its own size up to 10 ms in the indicated direction,
even this use of the answer saves only .539 ms.

After April we allowed **any one nondecreasing function of the
absolute sine** taking values in [0,10] ms, holding the sign,
with zero at zero. This includes thresholds and saturation. A
common profile can exploit the ordering of phases but cannot
consult each target separately when two phases require opposite
rankings. For a fixed sign s, both errors are distances from a
chosen magnitude to s(Y−L) and s(L−Z). Sort by distance in
cycles to the nearest sine zero, using exact fractions. That
orders the strengths including ties.

At each magnitude, increasing the fit further can only apply
to a suffix of that order. The cheapest suffix at zero gives
a gain bound by convexity. For the exact optimum integrate
the cheapest suffix slope between successive residuals. Every
slope only rises, so the shortest minimizing suffix can only
shrink. The script checks nesting. A second calculation minimizes
over all nondecreasing choices by dynamic programming. Flat
runs can slide to a residual or boundary or join a neighbour.
Both computations use integer weights and agree exactly.

| Cases | Zero-slope upper bound on saving | Exact best saving |
| --- | ---: | ---: |
| 561 early | .33255 ms | .03120 ms |
| 1335 April | .04695 ms | .01289 ms |

This bound concerns the scored cases and this sign and ordering
only. A different endpoint or dependence on direction, range or
recent behaviour remains open. OpenAI Codex wrote the tests and
reconstructed all 2,040 decisions separately from worksheet XML.
For a new test, locate both sources independently of timing and
measure B's next two arrivals on its own tag. Retain the
last-gap baseline and check movement before the cue.
