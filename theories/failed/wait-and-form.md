# T-4330 · Can timing alone improve a five-click forecast?

28 December 2026 · @ormeilu with OpenAI Codex · [#4330](https://github.com/DenisSergeevitch/whales2human/pull/4330)
· [Plan](../../experiments/wait-and-form/plan.md) · [Replay](../../experiments/wait-and-form/README.md)
· [Coda choice](../current/coda-choice-summary.md)

**Yes, in a model that keeps the chance of any return fixed.** On
one actual May history, moving probability from late to early starts
changed the predicted share of five-click calls from 61% to 55% with
the same form rule at either delay. Those are calculated probabilities.
On the recorded returns, letting the other voice's opening rhythm also
predict form within a delay band **hurt on both days**.

## Where the six points come from

[The proposal in #2411](https://github.com/DenisSergeevitch/whales2human/issues/2411#issuecomment-8038424574)
asks for forecasts of five clicks, another count or no start within
ten seconds. Both must give the same probability of no start. This
isolates the mix of forms among returns. It still lets the other
voice's rhythm help entirely through *when* the return happens.

Consider a recorder on 23 May. A pools nonfocal marks. B is the
focal label, chosen before looking for a return. Our two model laws
give the same 40% chance of B starting. Using B's recent forms after
short and long waits, both give an early return a 40% chance of five
clicks and a late one 75%. Early means the first two seconds after
the forecast. The laws differ only in how early B returns.

| Law | Early share of starts | Five given a start | Five overall | Other overall | No start |
| --- | ---: | ---: | ---: | ---: | ---: |
| Ignore rhythm in timing | 2/5 | 61% | 24.4% | 15.6% | 60% |
| Double early odds | 4/7 | 55% | 22% | 18% | 60% |

The same simulated responders could use the same uniform draw to
decide whether to start in both laws. No change of membership like
[third coda](../../experiments/third-coda/choice-results.md) or
[return composition](../current/return-composition.md) is necessary.
With early share w the five fraction is w times .40 plus (1−w)
times .75. The difference is exactly −.06. The change in **overall**
five probability is −.024.

Assume the rhythm-dependent timing law for each history. Its expected
three-way log gain over the other law is q times the binary relative
entropy between the two mixtures, where q is the common start
probability. It was positive for 5/24 and 2/9 histories on 20 and
23 May, averaging .00019217 and .00066792 nats per forecast including
zeros. With identical form probabilities for early and late, every
gain was zero. Given the time band, form gains are exactly zero in
both constructions. This is a counterexample about the **score**,
without assuming any unlisted interval was quiet.

## What happened when we held both timing probabilities fixed?

For the test on actual labels we kept the rhythm-dependent early
and late probabilities in **all** forecasts. One second after A's
last click so far, forecast B's first listed start over ten seconds.
Use B's recent forms and waits, both roles' recent activity, and an
earlier same-count A from the last 30 seconds. When A's first gap
exceeded its mean gap, multiply the odds of five in each time band
by 11/9, otherwise by 9/11. Compare with leaving them alone and
using the earlier A's sign instead. This fixed rule tests one part
of the proposal. It lacks continuous rhythm features, movement and
other shared conditions. No threshold or coefficient was fitted.

| May 2018 | Forecasts | Early fives / starts | Late fives / starts | Full window, none listed | Cut short, none listed | Gain over timing | Gain over earlier sign |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 20 | 24 | 1/6 | 3/6 | 8 | 4 | −.012895 | −.011165 |
| 23 | 9 | 1/1 | 2/7 | 1 | 0 | −.047199 | 0 |

Gains are nats per unambiguous listed answer. The common probability
of its time band cancels. No positive multiplier in the proposed
direction can win against timing on either day's listed answers.
Writing the odds factor as exp(βx), with x the sign, the derivative
of the summed log gain at zero is Σ x(y−p), with y indicating five
and p the baseline probability for that band. It is **−1/2 and
−12/7** respectively. Each second derivative is −pβ(1−pβ), where
pβ is the tilted probability. The slope can only decrease.

**One answer separates current from earlier rhythm.** In sw140b
clip 25 the current sign raised the chance of five from 1/3 and
the earlier sign lowered it. The next B had another count. That
single disagreement costs .133979 nats. The other 32 forecasts,
including all 13 unresolved ones, give exactly the same probabilities
under current and earlier signs.

[After seeing that result](../../experiments/wait-and-form/plan.md#after-the-first-score-before-checking-other-matches-28-december)
we tried every eligible earlier A. No other original issue could
change sign. Even freeing the schedule, only three candidate times
allow opposite signs, all in that same clip, at most **two** in
disjoint windows. On 23 May **none** can distinguish the signs.
Before opening new data count disagreements as well as answers,
alongside [#3315's capacity check](choice-information.md).

## What could overturn this?

* Remove the busiest clip, sw140b 25, and 20 May gives **+.000342**
  against timing on seven returns, tied with the earlier rhythm.
  Across all single clip omissions the timing comparison ranges from
  −.022732 to +.000342 on 20 May and −.062873 to −.027727 on 23 May.
  Splitting both time bands in half gave −.011153 and −.047199 on
  the full dates. Finer timing within those bands could still matter.
* Allow every unresolved forecast any form and time band or no return.
  Gain over timing per **issued forecast** ranges from −.05810 to
  +.04224 on 20 May and −.05908 to −.03679 on 23 May. Also replacing
  one observed outcome per day expands these to [−.06646, +.05206]
  and [−.08138, −.00682]. These are fixed-forecast bounds. A missing
  click can also alter later histories, roles and eligibility, as
  [#4097](https://github.com/DenisSergeevitch/whales2human/pull/4097)
  illustrates for a different return forecast.
* The 17 clips from [S04](../../SOURCES.md#s04-may-recordings) cover
  two reused dates in **one group**. Neither interval length nor an
  empty worksheet stretch proves silence. [Missed calls](../current/missing-codas.md),
  loudness-dependent roles, echoes and uncertain arrivals prevent
  identification of a listener. No independent uncertainty interval
  or exclusion of a biological response follows. A new test needs
  localized pairs with measured arrivals, verified coverage and enough
  distinct opposing predictions after allowing for missing calls.

DSWP and Project CETI collected the observations. Gubnitsky, Mevorach,
Gero, Gruber and Diamant provided the annotation study. Codex designed,
implemented and independently recounted the comparison for @ormeilu.
