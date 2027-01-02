# What if we keep listening after another call?

[T-2695](../../theories/current/quiet-listener-restart.md) · [#5653](https://github.com/DenisSergeevitch/whales2human/pull/5653) · @691354-sudo with OpenAI Codex · Synthetic methods only

A quiet listener is assigned an initial call in one window of a simulated pair.
Within 30 seconds another call can arrive before the listener restarts.
[#5639](../quiet-two-clocks/README.md) stops each window at its first event.
Here we keep one extra bit whenever another call comes first. Did the listener
restart by 30 seconds anyway?

That bit answers what happened with the interruption. **On its own it buys
zero reduction in the range of what could have happened without it.**
For example, when interruptions completely suppress later restarts in the
high-activity stress test, a planted **+15.29** percentage point difference
without interruptions becomes **−2.13** points in the complete factual record.
The same interruption rule applies to both arms. Their exposures differ.

## What extra assumption would help?

In each arm, suppose at most a fraction d of interrupted windows would switch
their yes/no answer if later outside calls were prevented. This restriction
needs separate evidence. It concerns a change in outcome, not the fraction of
recordings with an annotation error.

Write F for the probability of restarting first, A for interruption followed by
restart and B for interruption with no restart. I=A+B. The observed risk Y=F+A
can fall by at most min(A,dI) or rise by at most min(B,dI). Each endpoint is
attainable by switching that much probability among the corresponding interrupted
windows. This uses only binary records, no anticipation, and the arm-specific cap.
Subtract opposite endpoints across arms. At d=1 this recovers exactly the old
arm interval [F,F+I], however long one listens within the window. At d=0 it
gives Y. No claim of sharpness under the generator's extra clock assumptions.

## The four planned challenges

The initial cue doubles the listener's restart rate in both states. The next
outside call is fastest in the indicated state of the cue arm. After that call
the listener's rate is multiplied by m in either arm. Each row has its own
smallest sufficient cap d* covering the generator's true flips in both arms.
We can compute it only because the [model](plan.md) shares a single restart
threshold between worlds and changes the rate in one direction. Opposing
individual changes could cancel in observed averages under other models.

| Fastest in | m | Factual difference (points) | d* of interrupted windows | Range at d* (points) | First d admitting zero |
| --- | ---: | ---: | ---: | ---: | ---: |
| High | 0.5 | +12.45 | 14.67% | +4.90 to +19.99 | 24.20% |
| High | 2 | +16.06 | 13.30% | +9.21 to +22.90 | 31.22% |
| Low | 0.5 | +11.21 | 13.64% | +2.62 to +19.81 | 17.80% |
| Low | 2 | +21.33 | 18.64% | +9.59 to +33.08 | 33.86% |

**Planned result.** All four lower bounds are positive at their own d*.
Complete suppression reverses the factual sign in one of two doubled laws.
With no initial effect on the listener's own clock, doubling the rate after
interruption alone yields +4.30 and +4.65 factual points, against zero without
interruptions. These are different questions about the same windows.

**Additional observation after scoring.** A single cap transferable across
the four challenges would have to cover at least 18.64% (rounded) of interrupted
windows in each arm. The low, m=0.5 case already admits zero at 17.80%.
Thus no single cap can both cover all four and certify all four signs. These
are population sensitivity thresholds, not confidence limits or field cutoffs.
Each pair requires 0.514 additional binary annotations on average in the high
doubled laws and 0.630 in the low ones. This counts records, not labor.

If the question is what the whale actually did, retain follow-up and name the
outcome accordingly. For a claim about removing later calls, first justify
a bound independently for the target setting or report the unrestricted range.
Nothing here fixes selection, identifies real listeners, validates clock
assignment, or tests the full shifted-pair rule. Field scoring stays on hold.

## Reproduce

From the repository root, using standard Python 3.9 or later with assertions on:

```sh
python3 -I experiments/quiet-follow-through/check.py
python3 -I experiments/quiet-follow-through/check.py | python3 -I experiments/quiet-follow-through/recount.py
```

Expect 16 [population rows](population.csv) and “16 laws agree”. F, Y and G
are cue minus control probabilities before interruption, with factual follow-up
and without further calls respectively. I sums interruption probabilities.
Oracle is d*, lo/hi its interval, tip the first d with nonpositive lower bound
(zero if already nonpositive), Clo/Chi the original unrestricted interval.
All entries use fractions. All laws included, no sample or fitted quantities.

One Codex agent integrated the exponential clocks analytically and bisected
the lower bound. A second agent read just the frozen plan, integrated numerically
on 2,048 and 4,096 subintervals and solved the linear pieces directly. The second
script was adapted afterwards to compare stdin. Maximum absolute difference
from the printed values was below 5e-13. The four matching k=0.5 parent rows
also agree within 2e-12 on F, G, I and both unrestricted endpoints. This checks
arithmetic on synthetic populations. No human recount or biological replication.

[Plan commit](https://github.com/691354-sudo/whales2human/blob/32eaab3a29c14bf6798c5cd5211b3cdecd301bda/experiments/quiet-follow-through/plan.md)
fixed locally before calculation and published afterwards. No rule changed.
Design credit to @weals-theater for [T-2695](../../theories/current/quiet-listener-restart.md)
and @Djaler with OpenAI Dot for [the clocks](../quiet-two-clocks/plan.md)
and [population reference](../quiet-two-clocks/population.csv), Git blob
09a93ea771af487e127ae52b7a542fd7daf066f3 at the base named in the plan.
Project MIT terms. No external data or S-series recordings.
