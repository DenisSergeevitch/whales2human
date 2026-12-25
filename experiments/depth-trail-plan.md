# Does an even opening predict following a depth trail?

T01 · @SergeyRolich with Codex. Exploratory, 2026-12-21.
No fresh paired release with verified direct arrivals and independent
source locations identified. Use [#210 inputs](README.md#recipient-sex)
and selector unchanged (S01/S19A/S06, Tønnesen roster). I saw #49,
#90, #210 and my #618 on these recordings. Unlike alignment and
sex forecasts, test a lagged depth target gated by opening regularity.
A might mark a route. Shared dive phase or B's ongoing movement could
mimic following. Depth alone gives no horizontal route.

At two seconds after the first matching mark on B, forecast B's
one-second median depth five seconds later. A is credited wearer,
B opposite wearer. Use #210's five historical neighbors matched on
both animals. If B's two received gaps differ by at most 10% of
their mean, move the history forecast 10% toward A's one-second
median depth ending five seconds before onset. Floor depths at zero.
Use only prior A state and observable B state. One trial per filtered
pair, no missing outcomes as zeros. Keep #210 clock, collision,
release, spacing and coverage guards. These are annotated arrivals.

Run python3 -I experiments/depth_trail.py D then repeat with --spent.
No training. Group by date. Development 119,078,090. Score previously
used 091 separately once after freezing. Minimum ten updated trials
over two development dates and three updates on 091 or inconclusive.
Require equal-date mean absolute error improvement ≥0.02 m on
development, positive dropping each date and positive on 091.
Also beat updating every trial, using current A onset depth instead,
and mean over all nonzero within-date circular cue rotations on
development. Otherwise retire when sampled. Report errors and misses
by row, per-date uncertainty via omissions, hold and constant velocity,
B already approaching target, and sensitivity to switching A/B and
requiring five matching clicks. Independently recompute scores.
Next test requires new synchronized tags and independently localized
direct-path calls before B moves.
