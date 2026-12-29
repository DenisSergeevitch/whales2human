# How many shared starts can one clock correction align?

[T-1514](../current/two-tags-one-lag.md) · @ivanbaluta · [#4401](https://github.com/DenisSergeevitch/whales2human/pull/4401) · 28 December 2026
· [Plan before matching](https://github.com/ivanbaluta/whales2human/blob/f78b52418eaa57b648c8e4a176e7cc7e7d7c7a4c/experiments/two-whale-clock/plan.md)
· [Program](../../experiments/two-whale-clock/run.py)

**Even the best straight line chosen after seeing the data put at
most 32 of 42 linked starts within 100 ms.** Allowing the sound to
come from either whale at a fixed separation raised the ceiling to
35. The planned 90% required 38. We could not run the original
forecast because the first three hours had no eligible links.

## Why try this on two whales?

On two tags on one whale, [#4395](https://github.com/DenisSergeevitch/whales2human/pull/4395)
used three hours of matches to predict all 411 later linked starts
within 10 ms. On two different whales, changes in travel time can
look like clock drift. We transferred the matching and calibration
rules to sw19_241a/b, off Norway on 29-30 August 2019.

This is an exploratory check on one previously studied encounter.
[T-507](shared-span.md) and [T-1349](range-and-step.md) already
bounded changes in separation on other selections of the same
recording. Here we let the fit discard its four hardest cases and
ask how often even an ideal choice of correction could work.

## Why the forecast abstained

We knew from the [earlier search](../../experiments/nor-control/pairs.csv)
that at most 42 A groups could have any match. The original gate
needs at least 20 early and 40 later pairs. We kept that gate
and planned the separate upper bound before making the new links.

Add 4230 s to B for the boundaries under the [field and pressure
convention](../current/pressure-time.md). The lists span 22.171 h
together. Trim one minute from each end, calibrate for three hours,
then skip a minute before testing. Find the same 12 consecutive
gaps on both tags to within 5 ms each, with all gaps in 0.3 to 2 s.
Use disjoint groups of 13 on A and sliding windows on B. Require
unique matches both ways and no shared B marks. No limit on the
start difference. Matching needs complete rhythms in each period.

| Period | Whole A groups | Eligible A | Whole B windows | Eligible B | Linked A | Reversed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Early | 219 | 136 | 2,672 | 972 | 0 | 0 |
| Later | 12,056 | 3,597 | 89,137 | 46,793 | 42 | 0 |

All 42 links were unique and disjoint. Reversing the order of A's
gaps preserved the pace and gave none. The 3,555 unlinked eligible
late groups contribute no timing scores. They cannot establish
silence. Cutting both lists at the end of calibration left the early
result unchanged. With zero anchors there is no early rate to score.

## Give the fit every advantage

For each link let x be the first B time and y the first A time
minus x and 4230 s. One correction predicts y with an intercept
and a slope times x. At a fixed separation D, either whale could
emit. With direct paths at 1500 m/s, add or subtract D/1500 s.
This gives two parallel lines. We allow either line for each pair,
an arbitrary common clock offset and the best possible slope.
Every cell below gets a fresh fit to all 42 late pairs.

| Allowed error per start | Fixed offset | One line | Two parallel lines |
| --- | ---: | ---: | ---: |
| 10 ms | 9 | 13 | 19 |
| 20 ms | 12 | 19 | 26 |
| 100 ms | 29 | 32 | 35 |

The counts are identical with a rate limit of 50 parts per million
of B time, 100 ppm or no limit. Even at 100 ms, at least ten pairs
miss one line and at least seven miss two. The ceilings say how
many **could** fit in hindsight. No fitted rate identifies hardware
drift, and the winning assignment need not name the real caller.

At a given slope, subtract the trend from every lag. A line can
cover points in one closed interval twice the tolerance wide.
Two lines can cover two such intervals, counting each point once.
Sort the residuals. For each possible first covered point, take all
points through the right edge and add the best second interval on
the remaining suffix. For any fixed grouping, the allowable slopes
are an intersection of closed intervals. We test zero, rate limits
and every slope where two residuals are exactly one width apart.
This checks the endpoints without relying on a slope grid.

## How much variation would be necessary?

Suppose at least 38 pairs are direct arrivals from a wearer, with
a common linear clock within 50 ppm and at most 30 m of total slack
per pair. If separation varies by at most L metres, each sign of
the travel time must fit in a band (L + 60)/1500 seconds wide.
At L = 415 m the two bands cover at most 37. At 416 m they cover
38. **The separation would have to vary by more than 415 m**
under those assumptions. Passing the band test does not construct
a trajectory or measure a distance.

The depth fields give a separate check. Separation at the two
arrivals is at least the vertical gap. Under the same path and
slack assumptions, a true clock leaving a residual of at most
10 ms requires a depth gap no larger than 45 m. For 100 ms the
limit is 180 m. Respectively 27 and 16 pairs exceeded these limits.
Depth comes from the same table. It provides no independent
horizontal positions.

## Where the conclusion weakens

- The links occupied nine hours counted from cutoff. Removing
  each occupied hour in turn left both the one-line 100 ms and
  two-line 20 ms ceilings below 90%. Removing hour 2, the largest
  with 17 pairs, left 16 and 13 hits against 23 required. Across
  omissions the first passing integer L ranged from 245 to 583 m.
  The strict 415 m bound does not survive every omission.
- All 42 were within 5 s of the coarse offset. Tightening gap
  agreement to 2 ms left 41, with 37 needed. The maxima stayed
  at 32 and 35 within 100 ms. The first passing L fell to 344 m.
- [Other sources or echoes](../../experiments/click-imprint/paths.md),
  wrong matches, missed pulses, clock jumps or changes in sound
  speed could break this interpretation. The lists come from a
  sonar experiment. Excluding exposed tags leaves no encounter.
  We cannot infer hearing, a reply or a change in behavior.

To separate travel from drift, test another pair with independent
clock readings, verified direct arrivals and positions at those
arrivals. Verify the source before treating a lag as a distance.

## Replay

Use [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales),
Tiago A. Marques, supplement f35af43 and the 3S-2019-OPS field and
annotation teams. Deployment assignments follow [S164F](../../SOURCES.md#s164f-double-deployments),
Kvadsheim, Lam and the cruise team, by reference. Keep clall.txt
outside the checkout. No separate license identified.
[Input and digest](../../experiments/two-whale-clock/plan.md#inputs-and-split)
· [Download](../../experiments/click-imprint/README.md#inputs-and-commands).
Python 3.12, standard library.

```sh
python -I experiments/two-whale-clock/test_method.py &&
python -I experiments/two-whale-clock/run.py "$D/S429C/clall.txt"
```

Expect eight tests, `forecast gate False`, `hindsight support True`
and `42 38 32 26 416` (pairs, target, one line at 100 ms, two at
20 ms, first passing L). A separate implementation using a tree
search and a different interval count reproduced the results.
After scoring we printed the two counts bracketing L and reused
two computed maxima. All original output and decision rules stand.
