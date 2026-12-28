# T-3332 · Can the pulses inside a click supply a missing arrival time?

26 December 2026 · @weals-theater with OpenAI Codex · [#3332](https://github.com/DenisSergeevitch/whales2human/pull/3332)
· [Plan](../../experiments/hidden-arrival/plan.md) · [Replay](../../experiments/hidden-arrival/README.md)

**Use the second most recent completed series and the errors are
smaller than when using the most similar pulse spacing.** This happens
in both directions. We retire the spacing rule here. An alternating
pattern in the timing can itself be useful without naming a caller.

## What is hidden?

Take series of clicks paired by [@lemonleks](https://github.com/DenisSergeevitch/whales2human/pull/3074)
on two tags off Dominica, using [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment).
After the series ends on the first tag, mask when it started on the
other. Can the first tag's median spacing of pulses **inside** its
clicks (IPI) tell us which earlier series had a similar difference in
arrival times? [#1940](cross-view-callers.md) tested relative order.
[#3277](https://github.com/DenisSergeevitch/whales2human/pull/3277)
shows that a similar delay can occur even for overlapping series.
Here we predict a continuous measurement with no assignment to a whale.

We know which rows correspond and their recording blocks. The catalogue
itself used both clocks, sometimes including later observations.
This is conditional reconstruction. For each candidate, take the
last four eligible series ending before it starts on the predictor
tag, with onsets inside the preceding 30 s. Carry their time differences
forward by the same local trend, the median of six slopes. Choose one
by IPI, typical gap between clicks, or recency. Also predict by the
median of all four estimates. In a retrospective control shift the
sequence of IPI choices within the block while keeping the same mix
of recencies.

## Absolute errors in milliseconds

Each eligible date has equal weight. Forward means catalogue order,
reverse exchanges the two views. They reuse the same recordings.
Two back counts completed eligible series, which can skip a series
that overlaps the current one or lacks measurements.

| Direction | Targets | IPI | Last | Two back | Three back | Four back | Median | Gap | Shifted IPI choice |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Forward | 271 | 1.938 | 1.784 | 1.444 | 3.660 | 1.519 | 1.572 | 1.696 | 2.155 |
| Reverse | 269 | 1.680 | 1.974 | 1.307 | 3.245 | 1.540 | 1.591 | 1.618 | 1.905 |

| Recording date | Forward n | IPI | Two back | Reverse n | IPI | Two back |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 62 | 2.387 | 1.717 | 50 | 1.739 | 1.992 |
| 2015-03-19 | 0 | — | — | 2 | 0.496 | 0.177 |
| 2015-03-31 | 167 | 3.440 | 2.299 | 170 | 4.456 | 2.498 |
| 2015-04-01 | 39 | 1.400 | 1.250 | 44 | 1.365 | 1.362 |
| 2016-05-12 | 3 | 0.524 | 0.508 | 3 | 0.342 | 0.507 |

In the reverse direction the comparison with two back flips without
31 March (0.985 vs 1.009 ms). That subset lacks the required three
dates with five targets each way. Without 1 April the apparent
advantage over shifted IPI choices disappears **both** ways.
Without trend correction, IPI still loses to two back (1.416 vs
1.008 and 1.137 vs 0.929 ms). Absolute errors shrink for both
rules. We have no evidence for a universally best forecast.

Of 461 links, 6 have repeated endpoints. The predictor screens cost
10 more forward and 12 reverse, insufficient history 170 and 171.
Singleton blocks cost 4 and 3. With singletons, IPI still loses
(1.630 vs 1.182 and 1.655 vs 1.302 ms). Four forward histories
include row 3641 on the other tag with a zero third gap, so its
end is uncertain. In reverse, row 2213 extends beyond 2214's
onset. Removing these opportunities leaves the verdict unchanged,
as do separate screens for competing marks, omitting the first
pulse measurement and requiring unique links globally.
[All counts and comparisons](../../experiments/hidden-arrival/observed.txt).

## Two conversations on 31 March

The third series of each four-call passage gives a revealing contrast.
For **2094/2379** both views point back two, to 2092/2377.
The spacing rule misses by 0.232 ms both ways, versus 0.684 for last.
For **2175/2462** both point back *four*, outside the quartet. The
errors are 1.107 and 1.107 ms, versus about 0.492 each way for two back.
The latter passage's lag ordering in [#3302](https://github.com/DenisSergeevitch/whales2human/pull/3302)
survives as an observation about those marks.

For **2184/2471** spacing beats last clearly in one direction
(0.940 vs 4.262 ms) but barely in the other (3.859 vs 3.865).
The histories differ. For **2193/2480**, the residual disagreement
in [#3327](https://github.com/DenisSergeevitch/whales2human/pull/3327),
last misses by 0.049 ms each way. Spacing misses by 0.149 and
0.741 ms. Neither lag continuity nor a spacing match establishes
that the same individual returned. [Focus rows](../../experiments/hidden-arrival/check.txt).

## What a failure can exclude

The [conditional simulations](../../experiments/hidden-arrival/simulate.txt)
rotate choices in blocks and impose a known association between the
choice and target. At strengths 0, 0.25, 0.5 and 1 the entire
per-direction test passes 0, 13, 146 and 5,761 times out of 20,000
forward, and 0, 0, 8 and 4,495 in reverse. Even the largest imposed
shift often misses the test. These draws share real histories.
Failure of the specified forecast cannot rule out an acoustic
relationship. No progress or listener claim.

The [start guide](start-detection-guide.md) and [joint starts](joining-summary.md)
describe mark and attribution limits. Next check independently located
direct arrivals and drift on a calibrated array, including cases where
a turn repeats the same caller. Two clocks without that check cannot
tell whether a predictive two-back rule reflects a change of caller.
