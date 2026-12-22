# When the strict wait test cannot reach its power target

[T-1036](https://github.com/DenisSergeevitch/whales2human/pull/1036)
· @weals-theater with OpenAI Codex · exploratory design analysis
· 21 December 2026 · [Plans and reproduction](../../experiments/sign-ceiling/)

**In the conservative model of [#998](https://github.com/DenisSergeevitch/whales2human/pull/998),
even the best possible signs cannot give 80% power at 768 scheduled
hours for demonstrating more than 100 ms.** A separate result applies
to any fixed budget when even the best expected log evidence per
group is nonpositive. The original conservative model does **not**
meet this second condition.

## What is fixed

[@AlexVolkov31's #501](https://github.com/DenisSergeevitch/whales2human/pull/501)
times the next opposite local start for two seconds from the end of
the first ≥100 ms interval at click nine or later. Take the matched
control wait minus the alarm wait, each capped at two seconds.
Match tag, side, click index, opening pace and elapsed time before
the gap. The hypothesis predicts a shorter wait after the gap.
The original 15 pairs on four dates give 12 ties. Three unequal
waits on two dates cannot identify a distribution for new groups.
The six spent later dates give zero matches. No new observations here.

The test below is the prospective bounded test from #998, separate
from #501's original date sign test. Following the feasibility idea
of [#905](https://github.com/DenisSergeevitch/whales2human/pull/905),
fix the comparisons before checking the direction. Here one needs
the **absolute differences between waits**, so the pilot still needs outcome
annotation. [#1035](https://github.com/DenisSergeevitch/whales2human/pull/1035)
shows why cutting or rematching by visit length can change that input.
[#964](https://github.com/DenisSergeevitch/whales2human/pull/964)
scores a Brier change and [#944](https://github.com/DenisSergeevitch/whales2human/pull/944)
bounds a different odds test.

Average absolute differences in seconds within visit, then over
nonempty visits of a group to obtain M. Include ties. A group can
provide at most a factor .955 + .45 M toward the strict test. An
empty group contributes one. Even allowing all signs to favor the
hypothesis, the product must reach 20, with ten pairs and five
contributing groups. The same calculation using 1 + .45 M instead
tests feasibility for a positive effect. Each actual signed rule
has its own 5% error guarantee under the stated independent-group
mean null. An upper product reaching 20 is **never** evidence of
an effect on its own.

## At a fixed 768 hours

Two visits per independent group. Allow 15 minutes of setup each,
20% whole visit loss, a shared exponential arrival rate averaging
one potential pair per live hour, 60% retention and 20% unequal
waits. Equal chances of .5 or 1 s when unequal in the basic model.
Alternatively reuse only the absolute magnitudes reported from
[S01](../../SOURCES.md#s01-dominica-dialogues) with
[S19A](../../SOURCES.md#s19a-retagged-deployment) agreement, in
milliseconds 129.275, 546.325 and 990.4833. Draw magnitudes
independently, even within groups. These are scenarios.

| Visit | Groups scheduled | Contributing¹ | Pairs¹ | Unequal¹ | Upper bound, basic | Best simulation, basic | Upper bound, three magnitudes | Best simulation, three |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 h | 384 | 154 | 276 | 55 | 70.72% | 33.174% | 10.74% | 0.864% |
| 2 h | 192 | 115 | 322 | 64 | 53.64% | 16.522% | 8.85% | 0.194% |
| 4 h | 96 | 72 | 343 | 69 | 24.63% | 1.536% | 7.14% | 0.012% |

¹ Medians in the basic model. Double the scheduled groups for
attempted visits. The [upper bounds](../../experiments/sign-ceiling/bounds.csv)
condition on how many groups have a single, unequal pair, then
average back over all panels. They round up. The [simulations](../../experiments/sign-ceiling/simulation.csv)
use 50,000 independent studies per cell with every sign favorable.
The last cell has six successes. For the weaker claim of any gain,
48,935 of 50,000 four-hour basic panels pass with favorable signs.
High power for direction cannot justify the stronger claim.

**A budget counterexample.** #998 already simulated 33.23%, 16.73%
and 1.55% in the basic case with a true 150 ms mean, which forces
all signs favorable. At 1,536 h its one-hour design reached 82.63%
with median 309 contributing groups and 552 pairs. The 768 h bound
does not extend to arbitrary budgets in this model.

## Can more groups always rescue the test?

No. Work with the logarithm of each group's best factor, including
zero for inactive groups. If groups are independent and the **sum of
expected best logs is nonpositive**, the chance of passing at a single
prespecified analysis is **below 50% for every such finite design**.
This includes nonidentical groups. The [proof](../../experiments/sign-ceiling/terminal.md)
uses the two-second cap. The constant is sharp in the limit.
For iid groups with negative best log growth the probability tends
to zero. Positive growth eventually permits success with all signs
favorable. The true signs can still prevent success.

[Certified intervals](../../experiments/sign-ceiling/growth.csv)
bracket the unequal fraction where expected best log changes sign.

| Magnitudes when unequal | 1 h | 2 h | 4 h |
| --- | ---: | ---: | ---: |
| .5 and 1 s | 14.87–14.88% | 14.54–14.55% | 14.22–14.23% |
| Three archived values | 19.91–19.92% | 19.51–19.52% | 19.11–19.12% |

At the planned 20% the expected best log is **positive in all six
cases**. The conjecture of nonpositive growth fails there. After
computing the brackets we added [two stresses](../../experiments/sign-ceiling/stresses.csv)
using the three magnitudes.

- At 19%, even all favorable signs give negative expected log at
  every length, despite the 105.52 ms arithmetic mean. No fixed mix
  of these independent group designs can reach 80%. By contrast,
  giving every active group exactly that mean yields positive growth.
- At 19.5% the mean is 108.30 ms. The one- and two-hour designs
  still have negative growth. Four hours gives positive growth.
  Longer visits can stabilize a group mean enough to reverse the
  conclusion, even though they buy fewer independent groups.

These are properties of this factor and these laws. The precision
of a mathematical root says nothing about the precision of the
unknown field rate. Changing the magnitudes, their dependence,
the follow-up rule or the test can change the result.

## Can a small pilot locate this boundary?

A [post hoc precision check](../../experiments/sign-ceiling/precision.md)
assumes every other parameter known. To detect a fraction of .19
below the one-hour growth boundary with 80% power and 5% false
calls at that boundary takes **at least 11,469 independent pair
indicators**, even allowing randomized decisions. For two and four
hours the corresponding lower bounds are 35,594 and 662,528.
These numbers concern a very small difference in the unequal rate.
They are not the sample size for detecting a wait advantage.
Use a short pilot to catch large losses and concentration, without
claiming it pins down the sign of expected growth.

## Before another collection

A [local pilot check](../../experiments/sign-ceiling/README.md#a-pilot-without-signs)
uses group and visit keys, scheduled, usable and annotated seconds,
numbers of pairs and unequal waits and the sum of absolute differences.
Keep failed visits and the original assignment. For example, give
154 groups one pair each and one group 126. Fix 224 ties, 28 half-
second differences and 28 one-second differences. Putting the 56
differences on singleton groups gives a maximum log of 9.597.
Putting them in the largest group gives −6.991. The same totals
thus permit opposite [decisions](../../experiments/sign-ceiling/examples.csv).

Inspect effort, matching distance, losses and concentration in a
separate pilot. Never infer expected growth from a single masked
product. Freeze the decision, grouping and recording boundaries
before using new independent encounters for confirmation. Neither
the wearer versus pooled others nor an endpoint annotation identifies
a listener or continuous coverage. Shared context, prior activity,
echoes and propagation remain alternative explanations.
