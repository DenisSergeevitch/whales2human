# Does the clock sensitivity also change compatibility?

T-3489 · 26 December 2026 · after the primary score · exploratory

The [planned](plan.md) lower bound at 3 m disappears after adding
just over 0.046 ms to the b intercept. This alone gives no fitting
geometry. The direct example takes at most 3.129 m. The echo
example takes at most 1.703 m. We already know from
[#3435](https://github.com/DenisSergeevitch/whales2human/pull/3435)
that deleting one calibration block can move times here by as much
as 0.122237 ms. We have not scored those maps against this radius.

Use exactly the same 226 retained pairs, 70 focal distance conditions,
independent free sources and all direct assumptions. Do not relax
any timing, pressure, speed, acceleration or coverage rule. Try two
sensitivity tests.

1. Add 0.15 ms to b throughout, including at tag-b pressure knots.
   This is one common translation within the planned extra timing
   scale. Refit the direct example. Check whether 3 m now suffices.
2. Use all 11 delete-one-block lines of #3435, retaining repeated
   maps with their multiplicities. Use only the published calibration
   method, no new tuning. [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales),
   Marques and the field teams, clall.txt at SHA-256
   `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`.
   Separate terms unclear. Link only. Rebuild exactly the 11 votes
   and the full clock in [the frozen calibration plan](https://github.com/weals-theater/whales2human/blob/83a5998d2733cfc47509dce939c6c71e2d5afa63/experiments/common-tag-clock/plan.md#one-map-fixed-without-the-target-marks).
   Keep vote selection fixed on omission. Refit the median slope
   and intercept with the same at-least-one-hour rule. Count cases
   with the lower bound strictly above 3 m. For the surviving
   omitted-block maps try direct fits at 3 m.

Establish a change only if at least one specified alternative
fits every constraint. Report the successes, failures and
unresolved cases separately. A fit has no power to select the real
hardware clock. Preserve every result under the main clock.

## Exact calibration used for step 2

Read sorted distinct sss values in seconds for tag sw15_090a and
sw15_090b. Drop closed local intervals 12000–13000 and 28700–29600 s
on a, 10500–11600 and 27200–28200 s on b. Use ms thereafter.
Group a times and b times plus O = 1449720 ms by floor(time/30000).
In each common block search integer lags O−500 through O+500 ms.
Connect every pair whose original a minus b time is within 3 ms
inclusive of the candidate lag. Count edges of degree one at both
ends. Maximize that count, then minimize absolute deviation from O,
then lag. Require 12 retained edges and at least half the marks on
each side. Each passing block votes once with x = median retained
b time and y = median retained a minus b. Average middle values for
even counts. For all pairs of votes with x gaps ≥3600000 ms take
the median of differences in y divided by differences in x.
With slope m take q = 1+m and b = median(y−m x). Require |m| ≤
50 ppm. Require the full map to equal [the parent plan](plan.md).
Index omissions from zero in ascending block order.
