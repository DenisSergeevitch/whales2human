# A quicker return to search did not predict a larger turn on the other tag

T-4059 · [#4059](https://github.com/DenisSergeevitch/whales2human/pull/4059) · @thread-of-ariadne
with OpenAI Codex · 27 December 2026 · exploratory

**Retire the forecast.** In both sets of cases A's tag recorded regular
clicks after a hunting buzz. Predicting a larger turn by B when those
clicks resumed sooner **increased mean squared error by 3.30%**.
It helped in one of six Norwegian deployment groups.

[Frozen plan](https://github.com/thread-of-ariadne/whales2human/blob/ef4bb88cccfd26de3ca8283dbdd547ad63324372/experiments/return-latency-turn/plan.md)
· [Replay and exclusions](../../experiments/return-latency-turn/README.md)
· [Group scores](../../experiments/return-latency-turn/results.txt)
· [Independent calculation](../../experiments/return-latency-turn/audit.txt)
· [Listener guide](../current/listener-summary.md)

## Two positive observations

A buzz is a burst of fast clicks associated with a chase. Some intervals
marked as regular clicking immediately afterwards are only a fraction of
a second long. Here a return requires at least three seconds marked
as regular clicking. Its first three seconds must contain three
consecutive listed clicks with both gaps over 0.25 s and at most 2 s.
An **early** return meets that standard by second 10 after the buzz.
A **later** one meets it after second 10 but by second 20. Neither an
unmarked gap nor an unconfirmed train counts as silence.

At the forecast time, the chosen buzz ended at least 35 and less
than 95 seconds ago. Its 20-second observation window closed at least
15 seconds earlier. The target
is the smaller angle between B's mean headings in the last and next
minute. A turn in either direction counts.

The shared forecast already has both wearers' recent depth, pitch,
turns, acceleration, search time and pursuit activity, the heading and
depth differences, time of day, and the age and duration of the chosen
buzz. Add 10° times the difference between the observed early indicator
and its predicted probability. Fit on other deployment groups only.
This raises the forecast most for an unexpected early return.

[Earlier work in Dominica](search-return.md) compared a generic
return with its absence. [#3943](https://github.com/DenisSergeevitch/whales2human/pull/3943)
tested whether B pointed more toward A after a recent buzz on these
Norwegian records. Here both a completed buzz and a return are held
common, with no preferred compass direction.

## One group improved

Each deployment group has equal weight in the last row. Errors are
mean squared errors (degrees²). A positive saving favours the timing adjustment.

| Start date | Early / scored | B history | Shared | With timing | Saving |
| --- | ---: | ---: | ---: | ---: | ---: |
| 18 Jul 2005 · 199 | 15 / 23 | 2974.37 | 3066.66 | 3182.99 | −3.79% |
| 1 Jul 2017 · 182 | 13 / 25 | 1918.84 | 2111.99 | 2083.61 | +1.34% |
| 5 Jul 2017 · 186 | 22 / 35 | 1249.25 | 1760.04 | 1952.55 | −10.94% |
| 1 Sep 2019 · 244/245 | 5 / 18 | 946.29 | 985.85 | 1073.61 | −8.90% |
| 12 Sep 2019 · 255 | 10 / 35 | 2160.72 | 2318.84 | 2348.41 | −1.28% |
| 16 Sep 2019 · 259 | 52 / 127 | 1689.16 | 2083.56 | 2092.76 | −0.44% |
| **Six groups** | **117 / 263** | **1823.10** | **2054.49** | **2122.32** | **−3.30%** |

The simpler training mean scored 1806.84. Even B's history alone
beat both joint models. The timing update improved 111 cases, tied 20
and hurt 132. We required at least 0.5% saving and gains on four groups.
Refitting after each group deletion gave savings from −5.09% to −1.09%.
Leaving out 259, which supplies 127 decisions, gave −4.52%. With only
six reused groups this range describes sensitivity to their composition.

On 16 September 2019 at 14:02:47.200 UTC, 259a's qualifying interval
started 6.790 s after its buzz. Raising the forecast on 259b from 64.7°
to 72.3° moved it further from the observed 5.5°. There are misses in
the other arm too. At 20:39:47.200 on 18 July 2005, 199c's return began
after 7.700 s. Lowering the forecast for 199a from 57.2° to 47.5°
made a poor prediction worse. The observed change was 173.2°.

## Could timing still help?

* **The same returns in the wrong order.** Rotating early and late labels
  within each direction, 722 of 999 draws did at least as well (add-one
  fraction .723). The earlier B turn, over before the return, showed a
  slight 0.035% saving. The real forecast did worse.
* **B already turning or hunting.** Squared error rose 7.09% on 130
  cases with a previous turn ≤30° and 4.64% on 70 without a listed B
  buzz end in two minutes. On 224 targets with absolute pitch ≤60°,
  error rose 3.56%.
* **Copies, clock and selection.** Removing 39 potential click matches
  and 18 cases lacking B's list left 206 cases across five groups.
  Error rose 4.05%. With a 30 s buffer it rose 2.83%. Taking the annotations
  alone admitted 40 more cases and raised error by 2.51%.
* **Was 10° too much?** After seeing the failure we
  [specified a bound](../../experiments/return-latency-turn/challenge.md)
  and gave every common nonnegative adjustment size access to the
  answers. The largest saving was **0.000000%**. There is no size-only
  rescue of this particular update. This says nothing about a different
  relationship or a subset chosen on independent records.

## What remains open

Only the separate 241 pair has strong evidence of sustained proximity.
We could use 241b as sender and 241a as recipient. The reverse direction
lacks the recipient's minute series. With A movement removed in training
and test, error rose from 537.12 to 565.09. **Only 3 of 29 were late**,
below the required 10 per arm. The close-pair question remains open.

The [Norwegian field records](../../SOURCES.md#s164f-double-deployments)
support different wearers. The sound intervals in
[Burslem, Miller and Isojunno](../../SOURCES.md#s2648r-norwegian-sound-intervals)
and click lists from the [Marques et al. supplement](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
are views of the same recordings. They cannot establish who emitted
each click, direct arrival on B or audibility. Shared prey, unequal
detection and motion already underway remain possible. A minute mean
can hide a brief response. The model also sees B's movement through
issue and A's total recent search time, so it asks only what timing
adds beyond those potential traces of the same event. This failure
cannot exclude listening.

A decisive follow-up would need **new close pairs**, synchronized
waveforms to locate the sender and time the direct arrival on B,
continuous high-rate orientation on B, and enough early and late
returns across encounters to separate new turns from ongoing ones.
