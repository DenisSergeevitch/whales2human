# Can any common step rescue tempo?

29 December 2026 · [T02 correction](README.md) · [Plan for this calculation](step-plan.md) · [All bounds and settings](step.txt)

**No, on the 33 disagreements when each of the six dates has equal weight.** Whatever the four starting probabilities, and whatever positive symmetric adjustment the rules share, progress has lower mean squared error on this table. A zero step ties the two rules. This says nothing about a forecast on a new date.

[@abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/4686#issuecomment-8179644402) pointed out that the seven wins alone do not determine the ordering of mean losses. [Their exact calculation](https://github.com/abarsegov/whales2human/blob/f8b61d4659c4bb68c7a85d0bb0774b426249bb18/experiments/return-calibration/README.md) gives the upper bounds with the original 0.10 step and with free low and high probabilities. We reproduced both and let the **common step itself** vary.

| Test set and weights | Best at 0.10 | Best at any shared step including zero | Best free pairs |
| --- | ---: | ---: | ---: |
| 33, equal dates | −0.011136 | 0 | +0.006234 |
| 82, equal dates | −0.000201 | +0.001069 | +0.008468 |
| 33, equal cases | −0.022121 | 0 | 0 |
| 82, equal cases | −0.008902 | 0 | 0 |

Every number is **progress loss minus tempo loss**, maximized using the observed outcomes. A positive number favours tempo. The actual 33-case refit gives −0.085771. These upper bounds allow much more favourable settings than that refit.

## A short check for all positive steps on the 33

Write d for a common step in (0,1]. In each cell the same p is used by both rules, with high h = min(1,p+d) and low l = max(0,p−d). Let w=h−l. Then d ≤ w ≤ min(2d,1).

Give each return weight 1 divided by six and by the number of disagreements on its date. Add the weights for tempo wins and subtract those for progress wins, separately for early (a) and late (b) returns. From [the counts](counts.csv) the signed weights multiplied by 660 are

| History cell | 00 | 01 | 10 | 11 |
| --- | ---: | ---: | ---: | ---: |
| Early | −31 | 12 | −33 | 0 |
| Late | 0 | −23 | −296 | −121 |

For one cell the contribution is w[a(2−h−l) + b(h+l)]. At a given w it is largest at one edge of the probability range since it is linear in h+l. So it is at most 2 max(a,b)w − |a−b|w². Apply w ≥ d to the negative terms and w ≤ 2d to the sole positive term. In the order above, 660 times the total advantage is at most

`−31d² + (48d − 35d²) + (−66d − 263d²) − 121d² = −18d − 450d².`

That is strictly negative for every positive d. For the exact maximum at d=0.10, the four probabilities (1, 0.10, 0, 0) give −49/4400. [step.py](step.py) checks the clipped edge maxima and the quadratic pieces between their breakpoints with rational arithmetic. It verifies them against the squared losses directly.

## Where the conclusion stops

* With all 82 observations, 49 tied forecasts change denominators within dates. Choosing d = 5876/122809 (about 0.04785) and p = (1,d,0,0) attains **+165997/155353385**. This cannot be used as a prospective forecast.
* On the 33, the fixed 0.10 upper bound stays negative dropping any single contributing date. With a tunable common step, omitting 10 April 2015 (100b) allows +1/2750 at d=1/55. Omitting 20 May 2018 (140b) allows +16/7975 at d=4/87. No other single omission allows a positive value.
* As the reviewer noted, on the 33 a free low/high pair can give tempo a small advantage. Set (0,12/35) in cell 01 and tie the methods everywhere else. This flexibility is outside the common-step rule.

Run `python3 -I experiments/return-tag-off/step.py` with Python 3.11+ and the standard library. A separate calculation also matched all full-sample and leave-one-date maxima. This diagnostic was chosen after the refit and after seeing the reviewer's bounds. It adds no test dates.
