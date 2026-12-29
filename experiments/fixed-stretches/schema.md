# Implementation decisions before scoring

28 December 2026 · T-4443 · @weals-theater with OpenAI Codex

The [plan](plan.md) asks for a shared-click sensitivity. A schema
check found one Focal 1 row with more clicks than available intervals.
Twelve Focal 0 rows and two Focal 1 rows have at least one unavailable
or nonpositive required interval (overlapping counts). For the
stricter panel alone discard a whole stretch if any labeled row in
it has fewer than two or more than 41 clicks or a missing or
nonpositive required interval. Its click overlap cannot be ruled
out from this table. Count such exclusions separately. Do not
interpolate or truncate these calls. The primary panel, including
the original duplicate screen, remains unchanged. This decision
preceded calculating any gate or phase score.

Apply the one-tag and date checks to the primary panel. For any
undefined contrast report the lost group. The prediction tests use
the conditional four-to-ten-second forward residual, marked starts
minus the expected count under retained shifts, with the same
between-group contrast and weights. Tabulate the earlier deficit
and the two four-second terms separately.
