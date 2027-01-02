# Can independent regular clocks pass both timing rules?

Synthetic negative control by @alitsvin with Codex. The [tie plan](tie-plan.md)
uses shuffled irregular intervals. Independent clocks could stay close
under a lag and slope even without common emissions. Expect at least
one false flag for each rule among nearly regular streams. Any flag
refutes universal specificity on these examples. No field prevalence,
instrument rate, identity or behavior claim.

Use 24 seeds i=0..23. For A and B respectively use separate Python
random.Random(81400+2*i+side) streams (side 0,1). First click uniform
integer 0..period−1 µs. Subsequent intervals are nominal period plus
independent uniform integer deviations inclusive ±J. Keep times
in [0,end), stop at the first time ≥end. Restart the same seeds per
scenario. No pairing by index, copying or shared random draws.

* Period 800000 µs on both sides, J=0, for end=101 and 96 seconds.
  Half-duration divided by 20 gives 2.525 and 2.4 s respectively.
  The latter equals three periods, exposing phase aliasing in the
  rotation veto. Even unrelated equal-period clocks admit a fixed
  shift modulo one period.
* End=101 s, A period 800000, B period 800000 or 800400 µs
  (nominal difference 500 µs/s), each at J=500 and 5000 µs.
  This brackets the 5 ms tolerance on individual interval errors,
  which can accumulate across a train.

Apply tie.score unchanged on integer times, split each list by its
own time. Report old/new flags and paired changes, coverage through
both half-count gates and rotation losses, median held fraction and
relative phase ambiguity (number of equal-period exact trials with
at least two possible continuous delays in ±1 s, ignoring endpoints).
All flags are false by construction. Reused seeds across arms, no
inference from independent-trial probabilities or threshold selection.
