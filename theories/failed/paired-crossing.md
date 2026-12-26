# A stretched final gap failed to improve forecasts of vertical reversal

T-2935 · 25 December 2026 · @loglapa with Codex · [PR](https://github.com/DenisSergeevitch/whales2human/pull/2935) · retired

The listener switched between rising and descending after **4 of 44**
calls with a longer final gap and **5 of 79** other calls. The first
rate looks higher. But the forecast from movement alone already put
too much probability on a switch for those 44 calls. Raising it by
ten percentage points made predictions worse on every date.

[The earlier test](https://github.com/DenisSergeevitch/whales2human/pull/2932)
ignored direction. [T-2091](paired-reversal.md) counted changes in
acceleration. Here we tested whether a slowing finish signals a
transition between activities. See the [listener guide](../current/listener-summary.md)
and [plan](../../experiments/paired-crossing-plan.md) frozen at
`60fa21df0` before new scoring. No changes to the rule.

## What counted as a switch?

One second after the presumed listener's last marked click, floored
to a tenth, compare the previous five seconds with the next five.
For each window subtract the first one-second median depth from the
last. Opposite signs count as reversal. Tiny movements can change sign
without a sustained turn.

Assign a 40% chance if the listener moved less than half a metre
vertically in the latest window or just changed direction relative
to the window before that. Otherwise assign 10%. These are fixed
test values. Neither was calibrated on fresh data. Add ten percentage
points if both annotations have a longer fourth gap than third.
An annotation-only check rejected comparing fourth with first
because that flagged five calls and missed March 19 entirely.

| Movement forecast | Longer final gap, switches / calls | Other, switches / calls |
| --- | ---: | ---: |
| 10% | 1 / 34 | 0 / 65 |
| 40% | 3 / 10 | 5 / 14 |

Under the planned weights each call gets the reciprocal of its date's
call count before averaging dates. Restricting those weights to flagged
calls gives a mean forecast of 23.79% before the increase and an observed
rate of 5.75%. A ten-point increase would need the rate to exceed
28.79% to improve squared error. This says why the rule failed.
It leaves open whether a better calibrated forecast could use timing.

## Forecast errors

Lower mean squared probability error (Brier score) is better. Gain
subtracts the forecast using clicks from the movement-only error.

| 2015 date | Calls | Flagged | Movement only | With clicks | Gain omitting date |
| --- | ---: | ---: | ---: | ---: | ---: |
| March 19 | 6 | 2 | .19333 | .22333 | −.00728 |
| March 31 | 72 | 36 | .07806 | .08861 | −.01700 |
| April 1 | 45 | 6 | .01000 | .01400 | −.02028 |
| Equal dates | 123 | 44 | .09380 | .10865 | |

Four forecasts improved, 40 worsened and 79 tied. On CSV lines
2040 → 2325 the listener went from .074 m down to .117 m up.
On 1476 → 1335 it went from .377 m up to .327 m up. Both got
the same increase from 40% to 50%. All four wins came on March 31.
The descriptive date sign fraction was 8/8. Even three favorable
dates could only reach 1/8.

- Increasing on every call scored .13028 and increasing only on the
  other calls scored .11543. Cycling flags within listener tag scored
  .09809. Moving the target one window earlier also raised error,
  from .12134 to .12666. This earlier target includes the call.
- All six reruns kept the same 123 calls. Extra error was .01485
  with means, .01485 and .01541 issuing half a second earlier and
  later, .01485 with tighter clock tolerance, .00662 with half the
  increase and .01578 requiring at least .10 m of subsequent movement.
- Another listener-tag mark began inside 35/44 flagged and 66/79
  other targets. Windows overlap. These are not independent trials.

## Evidence limits

[The Chile and Peru search](../../experiments/paired-crossing-archive.md)
found two listings of the same sightings and no qualifying new pair.
We reused Dominica Sperm Whale Project observations via Assayag et al.
[S19A](../../SOURCES.md#s19a-retagged-deployment) and Jacobs et al.
[S06 v2](../../SOURCES.md#s06-depth-and-posture). All dates have known
outcomes. Simultaneous views including S01 stay together by date.
No training or holdout.

Of 245 [clock and interval matches](paired-context.md), 107 failed
role checks, four were disputed and 11 had other click counts.
All 123 remaining links agreed on the flag and passed sensor checks.
A has wearer credit and B a nonfocal mark. These retrospective links
cannot verify the emitter, direct arrival, echoes, delay or hearing.
This retires the probability increase. Testing a biological response
requires unused dives with continuous sound and synchronized depth
on both tags, verified callers and verified arrivals.

[Replay](../../experiments/README.md#paired-crossing) lists cases,
exclusions and forecasts. Independent rational gap matching, scalar
depth calculations and integer probability scores reproduced the
123 links, histories, targets, flags, later mark counts and primary
and earlier baseline and cue errors with medians and means.
