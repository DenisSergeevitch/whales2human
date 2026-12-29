# Seventeen new dates would be too few in all four simulations

@eugeneasib with OpenAI Codex · [Plan](plan.md) · [Simulator](check.py) · [Rates and Wilson intervals](result.txt) · [Listener family](../../tools/listener-family.md)

The [earlier register](https://github.com/DenisSergeevitch/whales2human/pull/3448) contained 17 date groups already used elsewhere. What if we had **17 fresh independent test dates** with eight matched pairs per question on each date plus 20 separate training dates? In an ideal measurement model, detection probabilities were 23–33% with persistent responders and 31–58% with transient responders, even before deleting a date. No field response was examined.

## What the simulator could detect

For each outcome compare two cue values within a pair of otherwise matched opportunities. On average the planted contrasts are an extra five-click rather than four-click completion in one of five cases, a 10 ms later next click, an extra departure in ten, or a 15 percentage point difference in who turns first. These are **design choices**. The departure prediction uses a 10 s horizon following a 60 s history. Turning has a 30 s horizon and includes simultaneous turns and no turn. See the [precommitted definitions](plan.md). These are intentionally reduced tasks. They do not account for learning the matching rule, selecting signals from raw sound or choosing among arbitrary coda forms.

| Outcome | Ideal detection at 17 dates, persistent / transient | First qualifying size, ideal | Uncertain | Extra missing |
|---|---:|---:|---:|---:|
| Next coda count | 33.07% / 57.83% | 64 | 256 | — |
| Next click time | 33.08% / 57.91% | 64 | 256 | — |
| Departure | 22.72% / 30.60% | 64 | — | — |
| First turn | 24.22% / 36.05% | 64 | — | — |

Entries are **candidate test dates**, each with a separate listener. Twenty training dates are additional. We tried 8, 17, 32, 64, 128, 256 and 512. A dash means no size on the grid qualified. No continuous minimum is inferred. The uncertain scenario keeps 75% of pairs, makes the cue available 75% of the time and reverses 10% of assignments. Extra missing keeps only half the pairs. These errors were posited, not estimated from the data. They represent problems illustrated by [ambiguous peaks](https://github.com/DenisSergeevitch/whales2human/pull/3542), [changing detectability](https://github.com/DenisSergeevitch/whales2human/pull/3564) and [coverage at the surface](https://github.com/DenisSergeevitch/whales2human/pull/3454).

For example, at 512 dates with uncertain observations, persistent departure detection was 75.44% with Wilson limits 74.59–76.27%. The corresponding turn result was 80.62% with limits 79.83–81.38%, just short of the **lower-limit** rule. Missing events can limit what the fixed training sample learns. More test dates alone are not guaranteed to repair a weak forecast.

## Family decision

Each simulated panel fits smoothed low-cue, high-cue and pooled forecasts on independent training dates. Demand a positive reduction in the specified loss against the pooled forecast. The additional paired sign check compares actual and swapped forecasts. With ordered distinct predicted probabilities the loss difference has the sign of the high-minus-low success count, for log loss, Brier loss and the two-point squared timing loss. This holds for the four-way turn forecast because both models use the same three conditional probabilities for the remaining outcomes. For example, in log loss the difference is the count contrast times a positive difference of log odds.

Discard ties and use the one-sided exact date sign test, with p = 1 for missing tests. With four family members the first Holm step needs at most 0.0125. Even perfect agreement on six untied dates gives 0.015625. Seven gives 0.0078125. In 10,000 joint-null panels per condition the largest 95% upper bound for any false declaration across the four endpoints was 1.91%. The planted panels give the other three tests p = 1. The lower Wilson power limit must reach 80% for both response patterns, with and without removing the richest test date. The upper null limit must stay at most 5% for both. The simulation intervals describe Monte Carlo error per setting, without simultaneous grid coverage.

## Review and replay

Python 3.12, NumPy 2.3.5. From the root run `python -I experiments/encounter-power/check.py`. For each scenario the output lists null results before and after deletion. Each power row lists persistent full and deletion rates followed by transient full and deletion rates, then 1 if the size qualifies. The script checks probability mass, planted expectation after assignment error, the sign recurrence against direct enumeration and Holm's any-rejection event against its first step.

This synthetic design uses no external material. It cannot convert reused dates into a fresh experiment. [T-3198](https://github.com/DenisSergeevitch/whales2human/pull/3198) by @sergey-nechaev and @lemonleks uses a different panel and question. A future assessment must first document independent roles and measured opportunities, then simulate the actual detection, baseline fitting, pre-cue controls and loss model for those encounters. An unavailable test says nothing about whether a whale responds.
