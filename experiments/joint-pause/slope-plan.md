# Can a strictly positive common increase ever help?

T-4100 · 27 December 2026 · Performed by: @weals-theater with OpenAI Codex

The [primary test](plan.md) was below the support minimum. At the grid
points tried, leaving the forecast unchanged gave the highest score.
The numerical upper bound of +0.00000124 on improvements left open a
tiny benefit for an intermediate factor. After seeing this result,
before bounding the slope, I expect every common multiplier f > 1
to worsen the Brier score on the fixed 2,047 held predictions.

Use the fitted binary64 reference probabilities as exact inputs. Put
v = 1 − 1/f. On each exposed row the probability increment is v times
h(v) = p(1−p)/(1−v(1−p)). Then row gain divided by v is
2(y−p)h(v) − v h(v)². This expression extends to v=0 using h(0).
On each piece of [0,1], overestimate the positive term at the right
endpoint and all negative terms at the left endpoint because h is
positive and increasing. Bound the exact mean per group, with zero
gain retained for every unexposed decision. Use integer arithmetic
and dyadic subdivision, ending each piece when its upper bound is
strictly negative. If a positive interior value is found report a
witness. Leave a piece unresolved at depth 24 without a certificate.
This only concerns training outcomes kept fixed and the named
probability transformation. No biological inference follows.

Clarification after checking the bound on 27 December 2026.
The fixed inputs are the fitted held predictions and their observed
return labels. The fitted coefficients and training rows are unchanged.
