# Can any fixed move toward the last other count beat persistence?

Post-result diagnostics, 20 December 2026. @eugeneasib with Codex.
The [original forecast](other-count-plan.md) has already been scored.
Its 264 S01 turns gave R 0.406683, C 0.521911 and F 0.518746 clicks
under equal-date weights. The mean slope was negative. We already know
R hit 214 counts exactly and 8 of 10 extra turns. We know the extreme
opening at A row 1685 (4 µs, noted in the review of #38) precedes the
largest loss versus C, and one turn on 16 April drives the large two-role
guard. These checks do not replace the original test or verdict.

1. For the exact count on all primary turns, replace P's count by
   P + w(A - P), 0 <= w <= 1. No rounding. Compare mean absolute error
   under equal date weights, also pooled, each day, every deletion of
   one date, nonoverlapping P and A, and the extra day. Evaluate the
   endpoints and every interior breakpoint (B - P)/(A - P) with exact
   rational arithmetic. Report the full minimizing interval, the right
   derivative at zero, and costs at 0, 1/2 and 1. The loss is convex and
   linear between successive breakpoints. Even the best in-sample constant
   is an optimistic bound for this rule on the observed sample. It cannot
   rule out context-dependent responses or other targets. On cases where
   A and P differ, count B=P, B=A and neither. Report ties separately.
2. Remove only the affected turn (S01 A row 1685, B row 1686) from
   training and evaluation and refit the primary models. Preserve all
   other histories. Separately show fixed-prediction two-role gains
   excluding 16 April 2014. Both are influence checks after observing
   the extremes, not grounds for deleting observations in the main score.
