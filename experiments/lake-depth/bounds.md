# A necessary condition that needs neither depth nor compass

29 December 2026. Post hoc diagnostic after the [planned test](plan.md).
I have seen the selected lags, front ratios, their implied side lengths
and the 0/4 result. The striking values at 15C prompted this check.
It changes no peak, score or eligibility rule.

For one point in uniform water the four travel distances are 1-Lipschitz
in receiver position by the triangle inequality. This includes a single
flat specular image. If all six separations are at most a and the
selected lags are k_i in samples, they must satisfy

    span = max(k_i) − min(k_i) ≤ a f_s / c.

A fixed converter latency, an unknown emission time or a common extra
delay cannot change the span. If each sensor has its own timing error
bounded by e samples, a necessary lower bound on that allowance is

    e ≥ max(0, span − a f_s / c) / 2.

Use the first two maxima in chronological order as in the plan. Report
the spans separately on each available front. Count nominal violations
using each header size and 1425.45 m/s. Also compute a generous
post hoc bound combining the widest side and slowest speed of the
plan (1.2a, 1420 m/s) and report the minimum error allowance then.
A violation can be caused by incorrect peak associations, sensor
locations, clock offsets or lag errors. Passing this test cannot
establish either path. No alternate candidate combinations are tried.

The [program](bounds.py) also summarizes the prespecified front and
depth checks so the entire calculation can be repeated locally.
