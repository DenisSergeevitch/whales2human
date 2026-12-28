# Can the same published score admit opposite changes in angular drift?

26 December 2026 · @Serouce · T-3626 · planned after seeing the simulation

The [primary audit](plan.md) recovered 253 versus 108 positive intervals
on 300 coupled trials. The [decision checks](decision-plan.md) add the
stranger gate. I know the timing counts, including 95 pairs with one
nominal window on each side. This separate check asks an algebraic
question on the same spent rows. No biological inference depends on
a simulated response model here. I have not yet computed the mirror
counts.

## An alternative path

For every local track in the same 356 pairs use the same tilt-zero
link, centres x in seconds and unwrapped bearing y in degrees.
Keep every centre when fitting the straight line L with an intercept.
Reflect the deviations from that line, so y* = 2L − y. Apply the
same mirror to every occurrence of a track. This preserves its mean,
full slope and residual sum of squares. Therefore the bearing gate,
standardized drift including its clip and floor, every whole-week
score and every other-day comparison are unchanged. For any two
nonempty subsets having slopes, each slope becomes twice the full
slope minus itself. Their difference reverses sign.

A useful witness needs observable windows before and after the sound,
a nonzero difference robust to rounding, and a mirror that could
still pass the angular step limit. It would demonstrate a limitation
of the **summary**, even on tracks that see both sides. This does
not require the original source of the sound to be a particular animal.
It also cannot establish that a second set of acoustic arrivals would
survive beam search, greedy linkage or detection.

## Counting rule

1. Use the files and inclusion rules of the [first plan](plan.md).
   Drop pairs with any window outside the listed recording span.
   For a before window require x + 30 ≤ t − 0.005 s. For an after
   window require x − 30 ≥ t + 0.005 s. Require at least two of
   each. The half step allows for the printed first-click time in
   [slow.py](../slow-listeners/slow.py). Count also the subset with
   at least three on each side. Overlapping windows are not
   independent observations.
2. On each side use ordinary least squares with intercept and all
   such centres, times in minutes. Let c be the after slope weights
   minus the before weights, zeros off each set. A slope weight is
   (x−mean x) divided by the sum of squared deviations on that side,
   with the same time unit throughout. Multiply by the caller side
   to orient the difference. Require |c·y| > 0.005 sum |c|. This
   protects its sign for any unrounded angles within half of one
   printed step. No tolerance is inferred from observed changes.
3. Let H project onto the intercept and time. For every adjacent
   step of y and of (2H−I)y, write the step as a·y. Require
   |a·y| + 0.005 sum |a| < 3° for both paths. Retain the original
   time grid and check gaps 30 or 60 s and length at least five.
   These are necessary local continuity conditions from
   [far.py](../adeon/far.py), which prints bearings to 0.01°.
   They do not guarantee the same greedy choices among multiple beams.
4. Use exact rational arithmetic on the printed data. Count the
   funnel in order, by deployment and pooled. For passing cases
   report distinct tracks, files, weeks and the number with each
   original sign. Report the smallest guaranteed absolute change
   (subtract the rounding bound) and maximum allowed adjacent step.
   Do not count repeated tracks as animals. Repeat giving the number
   left after dropping the busiest qualifying week, earliest on ties.

One certified pair is enough to show that the whole-track summary
alone need not identify the sign of a change on this sample. Zero
leaves this particular construction unverified here. This result
does not contradict any test that uses the time-resolved centres,
including [T-2570](https://github.com/DenisSergeevitch/whales2human/pull/2570).
No progress check. Run `python3 -I mirror.py DATA` from this directory.
Inspect the local per-pair table from `--details` to trace exclusions.
