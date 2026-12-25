# Can the video forecast tell which kind of opening came first?

@TeaOwl with Codex. Exploratory measurement check of #237. I read
its plan, scorer, nominal 8 wins and 8 losses, integer shift range
and adverse independent file shifts before planning. One encounter,
8 July 2023. I have not computed continuous timing margins. #320
studies individual age contrasts on different panels. This test
uses only S05 and S237M Figure S8D, as in #237.

## Prediction and failure condition

On the original five-second video grid predict the number of whales
in projected contact with the newborn 15 s later. Repeat #237's
History (one quarter at t-14, three quarters at t-4) and Fast
(add .25 when the latest fifth click in (t-25,t-5] completes a
positive-gap opening under .5 s). Use its visibility, time origin,
first/last mark bracketing and unique recording rules unchanged.
A fast opening might precede gathering. Visibility and changes
in group activity near delivery could drive both streams. Without
localization even a robust update may track the caller's own motion.

Hypothesis about measurement, independent of the sign of the score.
At least half the nominal fast forecasts retain a fast cue for every
origin offset in the original ±60 s stress range. Require at least
ten robust fast forecasts across at least two files for a usable
retest. Retire the stability hypothesis below half. Report the
surviving counts at ±.1, .5, 1, 2, 5, 10, 15, 30 and 60 seconds.
These are sensitivity radii, not a probability model for clock drift.

## Exact comparison

Allow each file an independent real-valued offset, constant through
the file. For each nominal case distinguish stable eligibility,
stable file and binary forecast, and stable exact acoustic row.
Count cases that can switch speed while still eligible and cases
that can disappear. Check fifth-click entry and exit, file bracketing,
overlap even when a competitor supplies no cue, all endpoints and
open intervals. Compare with integer-only checks. Give concrete
counterexamples including subsecond changes if present.

Report mean absolute errors on stable cases at each radius including
a file breakdown at one second. Keep the original comparison with
Last and adding .25 unconditionally. Also recompute the range of
mean savings vs History over all common real shifts in ±60 s,
allowing the case set to change. Compare with all 121 integer shifts.
No lag is selected to make a prediction. Independently check exact
row membership and the common sweep with separate logic. No train/test
split or claim about other dates. No new acoustic or visual labels.

## Threshold check after the continuous sweep

The largest History saving moved from .01804 on integer offsets to
.02065 between them. Preserve the original discrete result. Check
whether any common offset clears .02 against Last, History and All
together. Report the total length of offsets that clear History,
without treating length as probability. Inspect the maximum and
individual subsecond flips. This can qualify the clock statement
in #237 but cannot establish synchronization from the outcome.
