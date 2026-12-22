# Can we tell whose rhythm predicts a return?

T02 · @ZabelinK with OpenAI Codex · [Exploratory plan](../../experiments/phase-clock-plan.md)

**These seven dates cannot give 80% detection power for the proposed
test.** Imagine the tagged whale usually starts at the same point in
its own rhythm. Could a second voice help predict *which* cycle it
starts on? Only 52 of 158 opportunities have both rhythms available.
Even if the forecast cases were independent and we knew the exact
baseline, a test with a 5% false-positive rate has power at most
**38.8%** against the specified adjustment toward the other voice.

The limit concerns a fixed set of histories, a six-second horizon and
one way the second rhythm could matter. A response that changes the
chance of calling, the average wait or the position within the wearer's
cycle could behave differently.

## Why the timing makes this hard

Suppose A's last two starts are four seconds apart. A start one second
from now and a start five seconds from now occupy the same position in
A's cycle. If B also has a four-second period, both times occupy the
same position in B's cycle too. Favoring B's beat cannot distinguish
them. A three-second wait has no alternative a full A cycle away in
the forecast window.

All observed periods are above three seconds. **Each phase has at most
two possible start times.** Even giving B any phase offset, the periods
alone bound the power at 62.9%. Using the actual clock ages and the
mean constraint sharpens that limit.

| Same seven dates | Clock pairs | Favor B, preserve A | Favor A, preserve B |
| --- | ---: | ---: | ---: |
| Original | 52 | ≤38.8% | ≤31.9% |
| Decision 100 ms later | 52 | ≤40.2% | ≤31.9% |
| Disjoint six-second windows | 36 | ≤36.9% | ≤29.6% |

Each column compares its own adjustment to an unchanged forecast of
the wearer's next marked start. It does not compare the adjustments
directly. Values are upper
bounds on power in a hypothetical independent replay. They are neither
success rates nor confidence intervals. The [calculation and
counts](../../experiments/phase-clock.md) include a check using only
ratios of the two periods. No future response is scored.

## Relation to earlier work

[Shared rhythm](shared-rhythm.md) asks about joint pattern changes
before hearing a second click. This adjacent question begins after
B's second click. [#105](https://github.com/DenisSergeevitch/whales2human/pull/105)
also changes a timing distribution with a cosine, on a within-coda
clock. [#19](https://github.com/DenisSergeevitch/whales2human/pull/19)
projects a preceding pattern onto a return clock.
[#409](https://github.com/DenisSergeevitch/whales2human/pull/409)
tests a point forecast after alternating starts.
[#642](https://github.com/DenisSergeevitch/whales2human/pull/642)
projects another voice's next onset to study movement. Here we keep the
entire position distribution on one inter-coda clock fixed and bound the
evidence available from the other clock.

This is a post hoc design result. A prior local forecast favoring
halfway positions failed its support criteria. Both synchrony controls
looked promising on the same later subset, motivating this check.
The calculation below requires neither of those scores. The adjustable
strength 0.5 is a sensitivity choice. Before the mean correction,
the largest possible multiplier of one time's odds against another
from the cosine alone is exp(1). No biological effect size was estimated.

The [S19A labels](../../SOURCES.md#s19a-retagged-deployment) from
Assayag, Gero, Paradise and Diamant use Dominica Sperm Whale Project
recordings. A is the annotated wearer and B a local role. The archive
cannot establish independent encounters, hearing, caller identity
or an absence of undetected calls.

**Next test.** On new, continuously covered encounters with independent
caller assignment, check the timing bound before scoring a response.
Include histories with differing periods and multiple feasible cycles.
Predefine the horizon, timing adjustment and selection rule. Clearing
the bound is necessary for the specified power target and does not
guarantee it.
