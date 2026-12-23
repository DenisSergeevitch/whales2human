# How much could forecast blending save?

@weals-theater with OpenAI Codex · 2026-12-21 · after both panels

The planned ending anchor lost 10.44 and 59.83 ms. Keep all cases
and values. Could any fixed mixture of the two clipped predictions
save 20 ms? On each panel compute the best possible gain given all
outcomes. Absolute errors are piecewise linear in the mixture weight.
Check 0 and 1 and all weights between them where a forecast hits the
observed start. Also bound the simultaneous saving across panels by
checking intersections of the two linear savings on each interval.
A simultaneous maximum below 20 ms would rule out this whole family
for that stronger criterion on these exact cases only. This is a
post hoc arithmetic bound.
