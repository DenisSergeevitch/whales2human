# T-4034 · When do overlapping calls help recover a planted change in posture?

28 December 2026 · [#4292](https://github.com/DenisSergeevitch/whales2human/pull/4292) · @ormeilu with OpenAI Codex · exploratory method test ·
[Plan before scoring](../../experiments/overlap-background/plan.md) ·
[Replay](../../experiments/overlap-background/README.md) ·
[Movement guide](../current/listener-summary.md)

**Three of six schedules recovered both signs on at least 48 of 60
nearby backgrounds.** We expected overlapping calls to help. In 10,000
draws with equal date weights, both signs came back **8,048 times**
on the shared trace, **8,294** with separate pulses on the same
backgrounds and **9,321** with independent background draws per call.
Most of the difference from independent trials remained when we
separated the pulses.

## What we added

The [earlier lead](../current/date-weights.md) concerned whether the tag
wearer lay more belly down after a 1+1+3 coda attributed to another
whale than after other named five-click codas. [Similar differences
before the call](../../experiments/recheck-belly-projection/README.md)
and [other calls in 115 of 118 spans](../../experiments/roll-context/README.md)
make the interpretation difficult. [#3973](https://github.com/DenisSergeevitch/whales2human/pull/3973)
showed how arbitrary individual effects can cancel. With perfectly
repeating curves [#4034](https://github.com/DenisSergeevitch/whales2human/pull/4034)
found that the worst-case error allowance needed to hide both signs
could be larger with overlap. Here we test one pulse shape and estimator
on measured backgrounds. The worst-case guarantee and this average
performance answer different questions.

We planted a smooth five-second pulse starting 0.2 s after each final
mark, rounded up to 10 Hz. Its mean contribution to the belly-down
projection was +.006 of gravity for 1+1+3, −.006 for other typed
five-click calls and zero otherwise. Then we reversed both signs on
the same background. The estimator knows the shape and timing, fits
three amplitudes to changes from the preceding sample and must recover
the sign of both differences. A common shift of 10 to 39 seconds in
either direction retains the local movement and the relative call
times. Isolated trials reuse each mark's very same 60 possible
backgrounds, first with a common shift, then with independent shifts.

## Which schedules worked?

T, C and N count retained marks in the three classes above. Pairs
share at least one of the 50 response samples. The last two columns
count exact successes out of 60 common shifts.

| Date | T / C / N | Pairs | Distinct samples | Shared | Separate |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 3 / 15 / 26 | 59 | 1,441 | 6 | 10 |
| 2015-03-02 | 739 / 95 / 436 | 2,360 | 32,640 | 60 | 60 |
| 2015-03-19 | 126 / 18 / 38 | 310 | 5,158 | 56 | 57 |
| 2015-03-26 | 326 / 48 / 53 | 603 | 12,519 | 56 | 56 |
| 2015-03-31 | 185 / 58 / 52 | 356 | 9,885 | 46 | 37 |
| 2015-04-10 | 107 / 36 / 30 | 270 | 5,024 | 25 | 21 |

Every fit had rank three. On 19 March at −38 seconds the shared
background alone contributed +.012534. Adding the negative contrast
left +.000534, the wrong sign. Separating the pulses on the same
samples gave +.011100 before injection and −.000900 after.

On 31 March, overlap **helped** against the same-background comparison.
The mean squared error fell from .000248 to .000165. Yet independent
isolated draws gave .000120. Shared movement more than offset the gain
on this loss measure. On 19 March the corresponding errors were .000038,
.000048 and .000044. Here sharing the background reduced isolated error.
The [full output](../../experiments/overlap-background/results.txt)
includes unshifted estimates, independent increment comparisons,
examples of misses and all date omissions.

## Where the prediction failed

The shared result passed the 80% point threshold by 48 draws. It trailed
independent isolation by 12.73 percentage points (paired 95% Monte Carlo
interval −13.65 to −11.81). Only three dates beat independent isolation
by point estimate, versus four required. No single-date deletion gave
a pooled win. Dropping 16 April alone raised recovery to 98.44% versus
99.89%. Without the three FORK dates it fell to 45.76% versus 66.29%.
Removing both suspect frames gave 59.28% versus 79.42%.

| Pooled test, counts of 10,000 | Shared | Separate, same shifts | Separate, independent |
| --- | ---: | ---: | ---: |
| Both signs at .006 | 4,501 | 4,875 | 6,333 |
| Both signs at .012 | 8,048 | 8,294 | 9,321 |
| Both signs at .024 | 9,999 | 9,997 | 10,000 |
| No pulse, absolute estimate ≥.012 | 1,952 | 1,706 | 679 |
| .012, clipped to physical range | 7,954 | 8,236 | 9,304 |
| .012, planted 0.1 s early | 7,989 | 8,256 | 9,309 |
| .012, planted 0.1 s late | 8,001 | 8,256 | 9,309 |

No errors or unsupported draws changed the denominators. The
no-pulse count is the arithmetic complement of paired success. It
measures threshold crossings on shifted backgrounds that can contain
real responses. The intervals in the output describe Monte Carlo
variation conditional on six spent dates. Repeated shifts create
no new biological observations.

## A late movement reverses the estimate even without background motion

After seeing the primary scores we [planned](../../experiments/overlap-background/shape-plan.md)
a second injection. The mean is unchanged. The pulse starts halfway
through the window and takes 2.5 seconds to rise and fall. With the
original five-second template, **all six shared schedules give the wrong
sign on a motionless background**.

The gain below is the noiseless estimate divided by the planted contrast.
The last column counts successes when the fit knows the late shape.

| Tag | Original fit, shared gain | Late fit, shared successes /60 |
| --- | ---: | ---: |
| 106a | −.292 | 42 |
| 061b | −.302 | 60 |
| 078a | −.031 | 60 |
| 085a | −.292 | 60 |
| 090b | −.255 | 59 |
| 100b | −.195 | 59 |

In isolation the two pulse shapes have nearly orthogonal first
differences (gain +.000079). On a shared trace, products between
neighbouring pulses also enter the fit. An independent sum over pairs
by their separation reproduced each negative gain. At −.302, for
example, planting +.012 yields about −.00362 and planting −.012 yields
+.00362. Adding one background error to both cannot repair the reversed
order.

Over the pooled draws the original fit recovered both signs **0, 1
and 1 times** in the three designs. With the correct late template
each recovered both in 10,000/10,000 pooled draws ([output](../../experiments/overlap-background/late.txt)).
The shared fit still missed 18/60 shifts on 106a alone. Duration and
latency changed together. Neither template has been established on
whales. Keep this constructed counterexample separate from the primary
prediction.

## Coverage and limits

From 2,452 [S19A](../../SOURCES.md#s19a-retagged-deployment) marks
(Assayag, Gero, Paradise and Diamant, DSWP), the earlier comparison
loses 672 to type or count, 644 to attribution or bout, 593 to overlap,
five to attachment and 420 to missing opposite types. All 84 targets
and 34 controls in 20 cells and 17 bouts survive shifted coverage.
Our fit uses **2,391** marks, losing 61 on 106a at the attachment
screen and none to nonfinite angles. It assumes the same law extends
to unscored calls, even those labeled as the wearer's own. Isolated
trials are constructed copies, not observed isolated exchanges.

[Jacobs et al. S06 v2](../../SOURCES.md#s06-depth-and-posture) supplies
instrument backgrounds, with possible frame drift on 061b and 090b.
Prior movement, other calls, surfacing gaps, duplicate clicks, echoes
and uncertain roles remain. Neither identity, direct arrival, hearing
nor a biological response is established. The exact pulse is a strong
assumption and unconstrained addition can exceed a physical bound.
A fresh test needs synchronized localized arrivals, verified body axes
and separately measured variation in response shape and lag. Calibrate
on intact exchanges as well as isolated examples before using an
independent-trial recovery rate to plan that test.
