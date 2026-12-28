# Challenge the assumed separation

27 December 2026, after [the first score](initial.txt) under
[4ed7e142d2](plan.md). All eight nominal hits could be continuations on
b without losing any of 355 distinct arrival times. Four of 32 gaps on
141a were shorter than 2.2 s. Keep the 2.2 s stress throughout. Any
feasible assignment also satisfies every weaker floor. A minimum number
of changes at this floor need not hold at a weaker one. An initial run
stopped at a wrong byte offset in the tag-name assertion in the pressure
file, fixed before forecasting.

The flat 300 m model cannot describe the whole encounter. [T-401](../../theories/failed/norway-pair-separation.md)
reports exposure separation above 2 km. Does the same-source explanation
survive imposing the range differences at **every** ship transmission?

* Keep the predictions and all first-plan rules. Take all 363 schedule
  times and ranges in the [T-2648 extract](../click-imprint/review.md#rebuild-the-medians)
  as simultaneous distances to the same point. Use the nominal schedule
  on either acoustic clock. No fitted arrival times. For each slot at x
  with ranges a,b take necessary lower and upper separations |a−b| and
  a+b. Do not equate reported range with independently measured slant
  range without qualification.
* Hold a at horizontal coordinate zero and b at
  H(t) = max(300, max over slots of |a−b| − 2|t−x|) metres with time in
  seconds. This is the lowest 2 m/s Lipschitz horizontal profile covering
  those lower bounds with the original floor. This speed is illustrative
  as in [T-2648](../click-imprint/paths.md). Require both H and the
  full 3D separation ≤a+b at every x. Bound b speed by combining 2 m/s
  with its greatest vertical rate in quadrature. Compute travel from the
  source's position **at emission** to the recorder's at arrival, iterating
  as before. Report failures, max lower bound, violated slots under 300 m
  and a separate count of original hits still assignable together.
  These triangle tests cannot reconstruct a vessel track, other sounds,
  errors, bearings or detectability.
* For every same-b hit reconstruct the arrival at a of the b cue by the
  forward equation with a moving a receiver, 12 iterations from emission.
  Report margins to decision and to a's listed arrival, with no change to
  the score. Independently recount controls by scanning windows and check
  the published rank switches at all emissions, using a bracketing solver.
  Keep all ties in the original history counts. Count one physical
  candidate at a tied instant. Outputs count ranks from one including
  earlier ties, ordered by adjusted mark time separately on each tag.
