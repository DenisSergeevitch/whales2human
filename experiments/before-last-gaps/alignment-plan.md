# Follow-up after seeing the registration failure

27 December 2026 · Written after [the first result](result.txt).
The [original prediction](plan.md) failed. Near a true time within
2.1 ms, one-to-one matching finds 292 of 336 planted marks, but only
114 of 336 match at the same index counted from the end. That motivates
a measurement check. All outcomes from the first plan stay visible.
No new test of the original contrast.

## What could have gone wrong?

In each of the 28 control series we have 12 known times and the last
13 readings. Excess or absent marks change which event is called the
third from last. A reader can register many times accurately while
assigning the wrong events to a window. But an unmatched peak could
itself be the same event with a larger time error. Distinguish these
possibilities as far as these summaries allow.

* Match in time order within ±2.1 ms, without reusing any mark. Check
  uniqueness by separation. For matched events snap the measured
  times to the planted times. Leave all unmatched peaks in place.
  Require strict order. This removes the small measured offsets
  without changing membership. Compare total absolute R error before
  and after, and count whether the last mark and all three anchors
  correspond by time and by rank. For each anchor distinguish a
  nearby reading at a different rank from no nearby reading. Count
  strict terminal ordering on the original, snapped and planted lists
  to compare the local test with the longer span.
* Independently allow **all** true times to be read between 2.1 ms
  early and 12 ms late. This contains both the small registration
  tolerance and the late-mark rival. Also try symmetric ±12 ms and
  the original ±2.1 ms. Find the fewest omissions plus insertions
  needed to align the twelve planted marks to **any suffix** of the
  thirteen program marks, preserving order. Ignore any unused prefix
  as it may precede the plant. This is deliberately generous, a lower
  bound on edits within the supplied tails. Count how many need none,
  one or more. A missing mark and one inserted at a different time
  may also stand for a single displacement beyond the stated limit.
  Recheck by enumerating planted subsequences.
* Predict that snapping leaves at least 75% of total absolute R error
  across the 28 endings and that **fewer than half** admit an exact
  suffix alignment under the asymmetric tolerance with no edits.
  Both conditions are required to say the measurement issue extends
  beyond the small peak offsets on these controls. A failure leaves
  that interpretation unresolved. Check the totals with each station
  day removed. Do not call any mismatch a proven missed event.
* For the same 13 finished scenes, repeat the primary contrast with
  planted-call readings snapped. The real buzz cannot be snapped
  without truth. There is no identification of error frequency in
  real buzzes or on other recorders. All calculations reuse the same
  samples and are descriptive.
