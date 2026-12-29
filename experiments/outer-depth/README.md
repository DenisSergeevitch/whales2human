# Faster clicks in the middle did not improve the forecast for the outer pair

28 December 2026 · T-4513 · Performed by: @weals-theater with OpenAI Codex
· [Plan](plan.md) · [Outputs](results.txt) · [Checks](check.txt)

**Inconclusive.** Only six test runs had complete outcomes. The
[plan](https://github.com/weals-theater/whales2human/blob/6bab0c1a03eb5c9d83216e4f4ef8311fcc23ec4e/experiments/outer-depth/plan.md)
required eight. The planned adjustment increased squared error on
closure by 4.03%. It helped the deeper prediction but hurt the
shallower one. There is no estimate of what a whale heard.

## Test on three directions at Blake Escarpment

[T-2576](../../theories/failed/depth-choice.md),
[T-3368](../../theories/current/pace-depth-choice.md) asked which of two
neighbors to follow. Here a change
of pace on **one** track must help predict the **two** outer
tracks in opposite directions. If a better hunting layer draws
both, their vertical separation might shrink faster. But each
might return to a preferred depth independently. Even measurement
noise can make the current extremes look closer next time.
[T-1581](../../theories/failed/depth-direction.md) and
[T-3328](../../theories/failed/depth-surprise.md) already caution
against forecasting from another track's acceleration.

We require two consecutive full minutes with measured depth,
pace and bearings on all three tracks. Keep one triple per
recording, selected at the first qualifying moment before
checking the next minute. Separate directions by at least 20°
on both minutes. Define the outer roles by current depth only.
U is the shallower and V the deeper track. Our targets are
U's change in depth and **minus** V's change. A common vertical
displacement cancels from their sum. That sum is the change
toward one another, keeping the sign even after a crossing.
The middle track need not reappear.

Earlier and later deployments are separated by **whole runs**
of consecutive recorded start dates, even where unscored days
connect otherwise separate dates. Overlap and boundary runs
are quarantined. The day count below takes the union across
recorders. All this material has been used before.

| Period | Days | Runs | Recordings with ≥3 tracks | Pass day, file and track screens | Issued | Both outcomes | Runs with both |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Earlier | 143 | 91 | 514 | 423 | 56 | 43 | 11 |
| Quarantined | 14 | 2 | 293 | — | — | — | — |
| Later | 64 | 46 | 152 | 131 | 38 | 31 | 6 |

The 43 complete earlier cases trained two separate movement
forecasts and a forecast of the change in middle click rate.
All three use ridge regression with 23 fixed features including
each track's current depth, prior movement, both outer paces,
middle pace one minute earlier, angles and distances in depth.
The controls let a shallow track go deeper and a deep track
go shallower even with no response to the middle clicks.
One pooled preferred depth in a separate comparator is the
weighted mean of the three current training depths. Each run
has weight one split across its complete cases.

Measure middle acceleration by the log ratio of previous to
current click interval. Subtract the forecast for this log
ratio, divide by log(1.2) and clip to [−1,1]. Multiply by 5 m.
Add this same inward correction to each movement forecast.
A residual speedup of at least 20% therefore calls for 10 m
of additional closure. The scale was fixed before fitting.

## Outcome on complete later cases

Mean squared errors, m². Positive gain means the new forecast helps.

| Control or prediction | Shallow | Deep | Closure |
| --- | ---: | ---: | ---: |
| No depth change | 1984.28 | 1146.73 | 4286.58 |
| Continue last change | 508.18 | 2009.75 | 1942.10 |
| Halfway to training mean depth | 11996.02 | 7090.04 | 11357.63 |
| Ridge control | 1660.42 | 1737.23 | 2186.84 |
| Ridge with pace correction | 1747.62 | 1694.09 | 2274.96 |
| Gain over ridge | −87.20 | 43.14 | −88.12 |

Two runs improved. Dropping single runs left gains from −166.19
to −16.22 m². The 2.5th and 97.5th percentiles on 10,000
resamples of the six test runs with replacement were −302.82
and 129.06 m², with the training fit frozen. Given this support,
these are sensitivity summaries. They cannot establish independent
encounters or a population interval.

* Keeping only the first issued case per test run left five
  complete outcomes and increased closure loss by 7.97%. Excluding
  uncertain days from scoring changed nothing on complete cases.
* Reading each recording backwards and choosing the episode
  afresh left ten earlier and five later complete runs. Squared
  error rose 7.72% over the reverse fit. This does not give an
  independent sample or a forward-versus-reverse comparison on
  identical events.
* Mean absolute proposed closure change was 6.06 m. Adding the
  proposed changes to **test targets** once or twice would give
  +2.56 or +93.24 m² of gain. A multiplier of 0.972 on this
  artificial response would bring gain to zero. This diagnostic
  holds the observed errors fixed.
* With all predictions fixed, independent signed perturbations
  of the two measured endpoint depths by 3.634344 m each can suffice to erase the negative sign.
  This threshold is rounded. Neither a common offset nor
  the true measurement error is estimated.

## Missing endpoints

Let q be the proposed **closure** correction, b the unadjusted
forecast and y observed closure. The gain in squared error is

$$
G = 2q(y-b)-q^2.
$$

Adding kq to y raises the gain by 2kq². Allowing each endpoint
to move by ±e m can change closure by ±2e and gain by ±4e|q|.
Choosing signs by episode attains the extreme of the weighted
mean. The perturbation calculation uses no further cap on depth.

Seven of the 38 issued later cases lack one endpoint. Keep
each measured depth, allow a missing one anywhere from zero
to 1500 m, and now split each run's weight across all issues.
The sharp range of mean gains is **−1486.35 to +1847.35 m²**.
Each missing value enters linearly, so we can choose each end
separately. [check.py](check.py) also enumerates all 128 corners.

A [post hoc restriction](scale-plan.md) puts each missing
endpoint within L metres of that track's current depth. At
L=60 m every completion still loses, with gains from −277.66 to
−10.96 m². The best completion reaches zero at L=64.93232 m.
At L=120 m the range is −411.01 to +120.46 m². This is a
sensitivity parameter for missing catalogue values, without
a movement-speed interpretation.

## Could a weaker baseline manufacture a gain? (Post hoc)

[Scale plan](scale-plan.md) · [Scale results](scale.txt) ·
[Best-mixture plan](mixture-plan.md) · [Optima](mixture.txt)

Let E denote the run-weighted mean. Multiplying q by t≥0
gives mean gain

$$
2tL-t^2 M, \qquad L=E[q(y-b)],\qquad M=E[q^2].
$$

For a fixed convex mixture of controls L is the corresponding
mixture of the four L values. This gives the exact gain range
at every t. With M=45.3395 m², the complete forward cases give
L=−21.3917 m² for ridge. **Every positive scale hurts it**.
Over continuation L=8.5076 and over no change L=123.1314.
Even the optimal gain of 334.40 m² over no change leaves that
forecast far behind simple continuation.

Both movements can improve together for small positive t on a
weak baseline, since both movement-specific L values are positive
for no change. Maximize the smaller L over mixtures by checking
each control and every edge where the two L values cross. On the
first issue per run this maximum becomes negative, −5.59 m².
[scale.py](scale.py) also reports the extremal gains when missing
outcomes are chosen favorably. These are descriptive optimizations.

In a subsequent check we minimized closure error over all four
control weights (nonnegative, summing to one), with and without
also allowing t≥0. We intentionally used the test outcomes for
this comparison. The best control mixture attained 1308.44 m².
**Even with this hindsight, adding the positive pace term cannot
improve the optimum on the 31 complete forward outcomes.**

To verify, write b* for the best mixture. The control forecasts
include zero. All four fitted weights are positive, so the residual
y−b* is orthogonal to every control under the run weights. For any
other mixture b and t≥0, the change in loss relative to b* is

$$
E[(b-b^*+tq)^2]-2t E[(y-b^*)q].
$$

The second term is **+9.485t m²**, rounded. The result depends on
sample and direction. The best attainable loss falls from 736.10
to 729.56 on the five first issues with measurements and from
2284.04 to 2279.71 in reverse time. [mixture.py](mixture.py)
checks every face and verifies first-order optimality against
all controls and the pace term. In a separate transfer, choosing
weights and scale on training outcomes alone gives t=0.03365
and increases later loss from 2186.84 to 2188.33 m².
None of these additional comparisons repairs the shortfall in
independent support.

## Interpretation and replay

Pace is estimated from detected clicks. Missing detections, echoes
and orientation can alter both pace and estimated depth. The middle
track may be near neither outer animal in space. Whole-track and
day classification use later information. The minute grid is on
one recorder, so even a positive forecast could not establish
arrival at either receiver, attention, communication or a response.
See the [Listener guide](../../theories/current/listener-summary.md).

Use the 13 [pinned hashes](inputs.txt) under
[experiments/whale-minutes](https://github.com/DenisSergeevitch/whales2human/tree/88082edaae8bec698a3e16959898439d24224b44/experiments/whale-minutes)
as described in the [initial plan](plan.md). The first hash covers
days.csv with LF endings. The remaining twelve form the multiset
of SHA-256 values of the compressed .csv.gz files from the pinned
release. The reader verifies the exact multiset, common deployments
across the three folders and the day, recording, track and minute
indexes. It reconstructs the original manifest in memory in order
of first listed day and checks the plan's digest without printing
filenames. Thanks to @lemonleks
for [the minute tables](../../tools/whale-minutes.md), after
@abarsegov, to University of New Hampshire, JASCO Applied Sciences,
the ADEON team and NOAA NCEI for the
[acoustic archive](https://doi.org/10.25921/0ysj-0c90) and to
Bruce Martin and Jennifer Miksis-Olds for [day context](https://doi.org/10.6084/m9.figshare.16595684.v2)
(CC BY 4.0). Original source terms apply. Only code and summaries
here. The two extensions were recorded locally in sequence before
their calculations, after the earlier scores were known.

From this directory use Python 3.11 or later with NumPy (tested
with 2.3.5), without disabling assertions. Point to the complete
pinned input directory.

```sh
python -IB score.py ../whale-minutes
python -IB check.py ../whale-minutes
python -IB scale.py ../whale-minutes
python -IB mixture.py ../whale-minutes
```

In order compare [results](results.txt), [checks](check.txt),
[scale](scale.txt) and [mixture](mixture.txt), allowing rounding
in floating-point output. [episodes.py](episodes.py) contains the
common reader and selection rules. The checks use a different
triple enumeration, augmented least-squares fit, endpoint corner
enumeration and a direct calculation of the interior optimum.
