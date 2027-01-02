# Could a partial move help?

27 December 2026, after seeing the [first score](output.txt). Both wins over
E came with B already moving in the direction of X. A full move might
overshoot. On the same nominal primary cases compute, separately for E
and the trend, the best possible *single* weight w in [0,1] in hindsight
on the segment from that forecast to X. Minimize equal-date mean absolute
error. Check endpoints and all casewise zero-error breakpoints inside the
interval, choosing the smallest minimizer. Repeat without each date.
This is a ceiling for one shared adjustment on these rows. It cannot
establish a gain on new data or rescue the frozen forecast.

## Timing audit after the weight check

The planned movement screen ends five seconds after A completes the
ten gaps. Before interpreting the two nominal wins, for each compute B's
progress toward X in the minute ending strictly before the **first**
click of A's train. Use last marks strictly before both endpoints, same B
hunt as the forecast, ≤10 s stale or abstain. Report reduction in absolute
distance to X, also moving that window ±10 s on B while retaining the two
nominal examples. This checks order only on the proposed clocks.
