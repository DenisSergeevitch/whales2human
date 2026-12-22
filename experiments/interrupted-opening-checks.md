# Could a much smaller pull survive?

[Plan](interrupted-opening-plan.md) and primary criteria unchanged.
The planned 25% adjustment lost on all six scored development dates,
19.2066 → 29.8677 ms on 95 returns. The in-sample envelope, however,
has a minimum at about 3.18%, saving 1.1446 ms. Before examining
transfer or these extra controls, test whether such a small adjustment
needs A's entry time at all.

For each held-out development date learn a *single* pull fraction
from the other dates by minimizing equal-date absolute error over
[0,1]. Use the same exact breakpoint search as for the envelope.
Ties go to smaller fractions. Separately let each rival choose its
own fraction on the same training calls. Use the entered gap, the
duration-weighted expectation from the plan, the second gap of W
and its final gap. Neither fixed-position rule nor the expectation
needs A's timing after selection. Record how often A entered the
second or last gap. Also show scores when the entered gap is
neither. Reuse the fits from all development dates on later and
May groups. Report development right slopes by date and sensitivity
to rows with any sub-ms W, P or R interval (timing concern from
[#537](https://github.com/DenisSergeevitch/whales2human/pull/537)).
These are diagnostics on familiar recordings. They cannot overturn
a failed forecast or turn multiple combinations into independent tests.
