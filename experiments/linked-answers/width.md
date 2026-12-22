# Reusing an opening gap in #664

[T-965](../../theories/current/linked-answers.md) · [commands](README.md)

[Original rule](https://github.com/weals-theater/whales2human/blob/d6ed8fa4d17e91359fcc586014f21ebcdfdf943c/experiments/opening-width-plan.md)
on [S19A](../../SOURCES.md#s19a-retagged-deployment). At B's start, score
its absolute first-gap departure $y$ from its previous gap $b$.
Compare width $w$ to $q=\max(0,w+d)$ with $d=(x-v)/4$ from the
two latest absolute changes of the intervening role A. The saving
$D=L(w,y)-L(q,y)$ uses $L(w,y)=\max(0.8(y-w),0.2(w-y))$ in ms.
Average rows within each tag then tags equally. The early requirement
is ≥0.25 ms plus positive savings after dropping each score date.
Later must be positive. The reverse update and shifts must lose in both.

| Panel | n / dates | Observed | Free | Fix b | Fix b and a | Fix all five | Drop one date, all five |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Early | 736 / 7 | −0.928512 | 4.187273 | 2.406273 (418) | 0.477569 (532) | −0.084723 (635) | −0.405056 to 0.119006 |
| Later | 144 / 7 | −0.181639 | 2.262297 | 1.164134 (88) | 1.028847 (107) | 0.100003 (118) | −0.037864 to 0.227490 |

Parentheses count distinct scored targets also used at one of the
specified history positions in *another* case. Every row uses its original $b,w,q$ to evaluate its own error. Only
at the indicated history positions must an answer match its other use. Free errors attain their individual maximum
at $y=q$ by the two slopes of $L$. This bound allows changes that could
alter selection or donor widths. Original early losses for baseline,
new, reverse and shifted were 16.563346, 17.491858, 17.247656 and
17.427465. Later they were 12.639193, 12.820831, 13.025524 and
12.775136. Missing the baseline gate alone suffices to rule out a pass.

CSV line 3514 on sw119a has $y=25.7582$, $w=34.1667$, $q=119.395125$.
Its 404.1916 ms opening is also A's latest gap at 3515. Fixing it
replaces a possible +68.182740 with −17.045685, costing 1.521936 ms
in the seven-date mean because this date has just eight targets.
Line 1353 on sw078a recurs only as the middle A gap for 1357.
It still changes the bound, from +44.729140 to −11.182285 on that row.

**Post hoc check allowing width refits.** Keep the same starts, roles,
eligibility, all five prior gaps per selected case and thus the same
20 neighbors excluding the query date. Let each of the 101 remaining
early errors vary in $[0,\infty)$, shared across all its donor uses.
In a box of possible errors take the 16th smallest of the 20 lower
endpoints and likewise of the upper endpoints. These enclose every
possible refitted $w$ by monotonicity of order statistics.

For $d\ge0$, maximize $D$ at the highest error and lowest width.
For $d<0$, take the lowest error. As a function of $w$ below $-d$
this is $\max(-0.8w,0.2w-y)$, convex. Above $-d$ it is nondecreasing.
Thus one of the two width endpoints maximizes it. For infinite endpoints
use the limits $0.8d$ (widening) or $-0.2d$ (narrowing). Adding row
bounds gives 0.510091262 ms on the whole box as queries can favor
incompatible values for one donor. Subdivide on the 15 (line, ms)
cuts in [width_bound.py](width_bound.py), retaining **both** sides until each upper bound is
≤0.20 or cuts run out. The 408 resulting boxes cover every assignment.
Their largest upper bound is 0.199982609 ms. Cuts chosen after inspection
affect tightness only. The comparison to 0.25 uses integer arithmetic
on the decimal gaps after checking the original neighbor ranks and
widths. This is an upper bound conditional on these histories. Changing
predictors, eligibility or data may change it.

**Weaker condition, post hoc sensitivity.** Keep starts, roles, the same
cases and numerical inputs $b,a,u,v,x$. This fixes the neighbor lists
and updates while allowing earlier raw gaps to change. Starting at $a,b$,
propagate each known absolute difference $d'$ in either direction.
A gap next to $g$ may be $g+d'$ or $g-d'$. Intersect candidates across
uses, discard gaps below 15 ms and repeat until stable. Every consistent
assignment survives. Allow even changes violating readiness, take each
target error's enclosing interval and ignore joint constraints between
those intervals. Early there are 591 fixed openings, 44 with alternatives
and 101 unrestricted. Later there are 113, five and 26. Fixed-width
caps are −0.021400 and +0.101442 ms. Refit the early widths as above.
With 25 cuts specified by line and cut point in
`width_features.py`, the 2,136 terminal boxes give an upper bound
of 0.244921 ms. Preserving the model inputs suffices for exclusion here.
Preserving just the two forecasts need not preserve those inputs.
