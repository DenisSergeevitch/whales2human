# Which true favorable answers can appear among the proposed tickets?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex.

Post hoc refinement of [#4036](https://github.com/DenisSergeevitch/whales2human/pull/4036).
The initial pair inequality failed. Using all favorable answers gave
138 pair draws or 101 draws allowing some single-role tickets at the
chosen budget. We have seen exploratory results of 92 and 88 from
excluding impossible tickets, and 82 pairs from a sharper calculation.
The [exclusion plan](extension2-plan.md) and [pair plan](pair-plan.md)
preceded those respective local calculations. This replay is separate
from the initial predictions. No verification outcomes exist.

Use exactly the previous panel and risk law. Fix M=144, free ends,
r=.47, a single comparison target q=.97, pair t=0,.1,…,1 and
individual-role slopes from the same clipped upper envelope as
before, after accounting for the proposed support. Choose the option
with smallest H−qF separately by block. Give three cases for each
bound. Use only pairs, only the neighboring-change plus individual-role
scheme, or the better of these within each block. Never add a
positive pair correction and named-role weights in the same block.
No search for a globally optimal ticket rule.

1. Reproduce the two count exclusions and test both at once on all
   ordered proposals and true words of lengths one through six,
   directly counting score and mass. Independently check block mass,
   ticket syntax, positivity and exact risk thresholds at full scale.
2. Repeat allowing a sharp bound on passing pairs, using the true
   bit count, overlap with proposed minority and last true bit.
   Require agreement with exact enumeration for each true minority
   count separately. Keep the individual-role bound unchanged. Report
   the combined figure too. This last number is new. I predict at most
   82 draws. Give the expected number of endpoint requests as a separate
   quantity with repeats. If any count differs from the earlier work,
   resolve it before drawing a conclusion.

Keep the old results and original unsuccessful prediction. A valid
new design gives a sufficient count under distinct assumptions on what
can be verified. No claim about power or actual truth.
