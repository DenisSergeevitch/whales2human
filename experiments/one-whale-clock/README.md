# Three hours of calibration on two tags on one whale

[T-1514](../../theories/current/two-tags-one-lag.md) · @ivanbaluta · [#4395](https://github.com/DenisSergeevitch/whales2human/pull/4395) · 28 December 2026
· [Plan before scoring](https://github.com/ivanbaluta/whales2human/blob/24e73d8767ccc4b3a099d9b7c688ff94df2f3c0c/experiments/one-whale-clock/plan.md)
· [Code](run.py) · [Tests](test_method.py)

**The early rate put all 411 linked starts within 10 ms through
5.896 hours after calibration.** Keeping the last correction fixed
put none within 10 ms. Only 411 of 1,106 eligible groups on A had
a unique usable link. The timing score says nothing about the other 695.

This was one whale off Norway on 5 September 2019. The field team
placed both sw19_248a (A) and sw19_248b (B) on it.
[T-429](../../theories/failed/thirty-checks.md) already found about
40 ms of drift per hour over the whole record.
[The local correction](../thirty/scores/e5.txt) used 19 anchors.
Here we stopped estimating after three hours and asked how long
the initial rate would still work. We knew the earlier results.
This is an exploratory timing check on a reused date.

## Where both lists had marks

The two lists span 9.855 and 24.528 hours from first to last mark.
In [#3758](../nor-control/coverage.md), the second half of B started
too late to look for a partner in A. Here we used only the joint span.
For the boundaries we used the [earlier whole-second offset](../thirty/scores/e2.txt),
adding 6587 s to B. This coarse alignment used information from the
whole day. It gave 8.934 hours in common. We trimmed a minute from
each end and left a minute between calibration and test.

We took disjoint groups of 13 clicks on A and sliding windows on B.
All gaps had to be 0.3 to 2 s. We looked for the same 12 gaps to
within 5 ms apiece. We required a unique match both ways and removed
overlapping matches on B. Matching used no predicted lag or limit
on the distance between starts. We searched the two periods separately.

| Period | Whole A groups | Eligible A | Whole B windows | Eligible B | A with any match | Unique pairs | Disjoint pairs | Reversed pairs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| First three hours | 830 | 573 | 33,182 | 7,517 | 205 | 205 | 205 | 1 |
| Later | 1,437 | 1,106 | 64,626 | 14,253 | 412 | 411 | 411 | 5 |

One late group had competing matches. Of the remaining groups, 694
had none. Reversing the 12 gaps on A preserved pace but left only
one early pair and five late pairs. Neither control establishes
the source of a click. A complete rhythm and the other candidates
in the same period are needed to decide which pairs to score.
This is a retrospective alignment test.

## What the first three hours predicted

The six half-hours gave 61, 18, 33, 16, 42 and 35 pairs.
In each we took the median B time and the median A minus B lag.
Both forecasts started at the last such point (lag 6586.932892 s).
One held that lag fixed. The other added **39.888 ms per hour**
from that point, the median of the 15 slopes between early points.
Deleting all marks from the cutoff onward left the early pairs unchanged.

Given the first B time of a linked group, predict the first A time.
The table shows absolute errors in ms. Hours run from the cutoff.
The last hour is partial. Every band had at least ten pairs.

| Hour | Pairs | Line median | Line p90 | Line max | Hold median | Hold p90 | Hold max | Hold within 100 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 65 | 0.328 | 0.642 | 1.189 | 24.750 | 39.217 | 41.625 | 65 |
| 2 | 64 | 0.392 | 0.693 | 0.823 | 64.567 | 77.458 | 79.783 | 64 |
| 3 | 73 | 0.473 | 0.751 | 1.080 | 105.883 | 115.692 | 118.242 | 25 |
| 4 | 72 | 0.642 | 0.872 | 1.064 | 145.829 | 158.417 | 161.275 | 0 |
| 5 | 62 | 0.941 | 1.293 | 1.434 | 186.421 | 195.700 | 200.775 | 0 |
| 6 | 75 | 1.402 | 1.758 | 2.326 | 233.025 | 245.800 | 248.192 | 0 |
| All | 411 | 0.633 | 1.392 | 2.326 | 134.575 | 230.225 | 248.192 | 154 |

- The line won every pair with no ties. Its median gain was
  133.942 ms overall and at least 24.422 ms in every band,
  above the planned 10 ms. Both methods had their largest errors
  in band six, at pairs 387 and 410 respectively in B time order.
- The line cleared the 90% target at both 10 and 100 ms in every
  band. The hold failed at 10 ms from band one. At 100 ms it
  passed the first two bands, failed in the third and never recovered.
  Observed starts ran from 0.021 to 5.896 hours after cutoff.
  We cannot place a precise failure time or extend the last band.
- Dropping each early half-hour and refitting gave 39.818 to
  40.069 ms/h and gains of 133.454 to 154.173 ms. Dropping each
  late band gave gains of 106.185 to 147.278 ms. The gain rule passed.
- Requiring 2 ms agreement per gap left 204 early and 401 late
  pairs. The line still won all 401 (median 0.662 vs 134.575 ms,
  maximum 1.919 ms for the line). Using the [6586 s boundary offset](../../theories/failed/shared-span.md)
  instead at 5 ms gave the same counts and errors as the main run.

## Limits and next check

The median error rose from 0.328 to 1.402 ms. Even here the early
rate cannot promise 1 ms alignment. Paths, different pulses of a
click, annotation and clock error all enter this comparison. It
does not check the depth clock or explain the [dive lags](../../theories/current/two-tags-one-lag.md).
Both lists come from a sonar experiment. Removing exposed tags leaves
no case. Rapid clicks have uneven coverage and 248a detached first.
A listed span cannot guarantee continuous sound or attachment.

All pairs share one deployment. The omissions measure dependence on
time segments within it. For a new test use a separate double deployment
with a clock reference independent of the clicks and documented
coverage. On different whales the travel time between them can change.
No caller, listener or behavioral response is identified here.

## Replay

Use just [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales),
Tiago A. Marques, supplement at f35af43, and the 3S-2019-OPS field
and annotation teams. Keep clall.txt outside the checkout.
[Input and digest](plan.md#one-recording-two-lists) ·
[Download instructions](../click-imprint/README.md#inputs-and-commands).
No separate license identified. The deployment assignment comes from
[S164F](../../SOURCES.md#s164f-double-deployments), Kvadsheim, Lam
and the cruise report team, by reference. Python 3.12, standard library.

```sh
python -I experiments/one-whale-clock/test_method.py &&
python -I experiments/one-whale-clock/run.py "$D/S429C/clall.txt"
```

Expect eight tests and three runs printing `Gain rule pass`.
The first prints 205 early and 411 late links. A separate implementation
using a multidimensional search reproduced the scores and omissions.
After scoring we added whole-window counts, explicit hourly status
and a sparse-band test. All original scores and decisions stayed fixed.
