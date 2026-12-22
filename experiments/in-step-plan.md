# T-1099 plan: whales start codas together. Is that set by the last round of calling?

@lemonleks with omp (Claude Opus 5.6) · frozen before any number marked "not computed" below was computed

## The question

Near a tag, whales often start codas within a second of each other, about twice as often as the listener's own rhythm predicts ([#548](https://github.com/DenisSergeevitch/whales2human/pull/548), [#737](https://github.com/DenisSergeevitch/whales2human/pull/737)). It looks like a reaction: one whale calls, the other joins in. There are two other ways to get there.

1. **The last round.** Whales call in rounds, about 4.4 s apart. If each one times its next coda by its own last start *and* by the other's, both arrive together without reacting to anything new. Schulz's thesis suggested this, since many overlapping codas start less than 150 ms apart ([Schulz 2007](https://hdl.handle.net/10222/84825); we could read it only through a search service's summary).
2. **An unheard trigger.** Something else sets off both whales at once.

These three predict different things, and nobody has compared them.

## What we knew, and what we had not computed

All recordings here are reused, and joining on them is known. So the work is exploratory, with a plan.

- **Known.** Joining: hazard ratios 2.04 (#548), 2.54 and 2.10 (#737). Starts within 0.2 s of the other's: 2.13 times the expected number in 2014–2016, 1.02 in 2018 (#737). An excess of wearer starts 3–4 s after the other's coda ends ([#929](https://github.com/DenisSergeevitch/whales2human/pull/929)). Close pairs do not stand out from starts moved by up to 0.5 s ([@aklto](https://github.com/DenisSergeevitch/whales2human/pull/737)).
- **Not computed.** How far the other's timing in the last round moves the listener's next start. How much joining is left once both whales' last rounds are known.
- **Seen while building the tools.** The listeners' own intervals, and how the two starts of one round are spread around each other. The scorer was developed on simulated listeners only.

## Data

The three cohorts of [#1085](https://github.com/DenisSergeevitch/whales2human/pull/1085), read by its unchanged script: the tag wearer listens to others (2014–2016 [S19A](../SOURCES.md#s19a-retagged-deployment) and 2018 [S04](../SOURCES.md#s04-may-recordings) tags), and other labelled voices listen to the wearer (S19A). Together 2,999 silences with 2,800 starts on 16 dates. 21 silences that end within 1.5 s of their own beginning are left out.

**One coda marked twice** would look like a perfect joint start. 275 of 3,682 codas of the other whales are left out, because they share a click with a coda of the listener (within 1 ms) or repeat all its gaps (within 3 ms): one coda in two rows, or an echo.

A silence runs from the end of a listener's coda to its next start. Its **last round** holds everything up to 1.5 s after the listener's own last start. Everything the others start later belongs to the **current round**.

## Test 1: does the last round pull?

The **offset** is how much later than the listener the other whale started in the last round (negative if earlier, only within 1.5 s). The **pull** is the share of the offset that the listener makes up: with a pull of 0.3, a listener whose partner started 1 s after it starts its next coda 0.3 s later than its own rhythm says.

- Regression of the time between the listener's two starts on its own past (usual interval so far, last two intervals by how steady they are, coda duration) and on the other's offsets in the last three rounds. The pull is the coefficient of the latest offset.
- A silence is followed only until the *other* whale starts in the current round, or 8 s. After that the listener might react to the present.
- Rank-based (Gehan), so it assumes no error distribution.
- $p$: 4,999 shuffles of the offsets among about 10 neighbouring starts of the same listener.

| Reading 1 | Condition |
| --- | --- |
| The last round pulls | pull > 0 with p ≤ 0.05, and > 0 both when the wearer listens and when others listen |
| … without a gain on held-out dates | the same, but the offsets do not improve the forecast of starts on dates left out of the fit |
| No pull shown | otherwise |

## Test 2: is the last round enough?

A hazard ratio compares silences of the same listener that have lasted equally long: how much likelier is a start in the first second after another whale's start? It is computed four times, each time with more of the past in the model:

1. nothing but the length of the silence, as in earlier work;
2. plus the listener's own rhythm: time before or after its forecast start;
3. plus the pull;
4. plus everything else in the others' last rounds: time since their last start, their own rhythm, how steady it is, and whether both forecasts agree.

| Reading 2 | Condition, from step 4 |
| --- | --- |
| The current round matters | 95% interval above 1.25 |
| The last round is enough | interval below 1.25 |
| Undetermined | neither |

1.25 is a little more than simulated listeners without any reaction leave at step 4 (table below).

## Test 3: too fast to be a reaction?

A whale cannot react to a start it has not heard, and hardly within 0.15 s of hearing it. On the tag, the time from the other's start to the wearer's start is what the wearer had to react in; for other listeners it is longer than what they had. So the step 4 hazard ratio is split at 0.15 s.

Here a wrong label would do the most harm. So this test counts only pairs that must be two whales: the one that does not carry the tag has a pulse interval more than 0.1 ms from the wearer's. The 2018 tags count too, since no two rows share a click there ([#737](https://github.com/DenisSergeevitch/whales2human/pull/737)). The past still uses every coda.

| Reading 3 | Condition |
| --- | --- |
| Starts coincide faster than a reaction | interval for 0–0.15 s above 1.25 |
| A reaction fits | interval for 0–0.15 s below the estimate for 0.15–1 s, and not above 1.25 |
| Undetermined | neither |

## What the three readings mean together

| Last round enough? | Fast starts? | Then |
| --- | --- | --- |
| yes | any | Joining is rhythm. Schulz's suggestion holds, and "answers within a second" are not answers. |
| no | no | Reacting to the current start fits. |
| no | yes | Neither the last round nor hearing the start explains the fastest joint starts. Look for a trigger. |

All intervals leave out one date at a time.

## Simulated listeners

Real silences and real other whales; only the listener's next start is drawn, with the real spread around its own rhythm. Each row is 18 data sets; every number is in the [checks](in-step-checks.md).

| Simulated listener | Pull found | HR 0–1 s, step 1 | HR 0–1 s, step 4 | Clear pairs, 0–0.15 s | Clear pairs, 0.15–1 s |
| --- | ---: | ---: | ---: | ---: | ---: |
| own rhythm only | −0.03 | 1.17 | 1.05 | 0.95 | 1.03 |
| pull 0.25 | 0.24 | 1.21 | 1.04 | 1.01 | 1.03 |
| pull 0.5 | 0.48 | 1.28 | 1.05 | 1.01 | 1.04 |
| aims at the others' next start | 0.53 | 1.23 | 1.05 | 1.02 | 1.04 |
| joins 30% of current starts after 0.15–1 s | −0.02 | 1.83 | 1.67 | 1.04 | 1.84 |
| both a pull of 0.5 and joining | 0.46 | 1.89 | 1.58 | 0.99 | 1.77 |
| an unheard trigger sets off both, 20% of rounds | 0.04 | 2.35 | 2.16 | 2.65 | 1.91 |

The standard deviation between data sets is about 0.05 for the pull and for the logarithm of the step 4 ratio, and 0.11–0.23 for the logarithm of the ratio at 0–0.15 s.

In closed-loop toys, where two simulated whales time themselves by each other for hundreds of rounds, a mutual pull of 0.4 and nothing else gives a hazard ratio of 1.63 at step 1 and 1.09 at step 4. So the last round *can* fake joining, and step 4 removes it.

## What this cannot show

- **What a trigger is,** or that a whale heard anything. A tempo that both whales change at the same moment, with no trace in the last rounds, counts as "the current round" here.
- **Direction in full.** The pull says that a listener's timing follows the other's last start. Which whale leads a group is another question.
- **Independence.** 16 dates, one of which (2 March 2015) holds 40% of the starts. Tags are not independent whales.

## Details for a recount

- **Intervals** run from start to start of one listener. 12 s or more is a pause and does not count. The last two are *steady* if they differ by less than 0.25 s, *middling* below 0.6 s, otherwise *unsteady*. Two more classes have only one interval, or none.
- **Usual interval:** median of the listener's earlier intervals on that tag, from five on, otherwise the median of its cohort.
- **Regression.** Response: time from the listener's last start to its next one, minus the usual interval. Terms: last interval minus usual (one slope per class), the one before (one slope per class with two intervals), own coda duration, offsets at the listener's last three starts (0 without a partner). Pairs are compared within one class and cohort. Corner smoothed over 0.05 s, ridge 1.
- **Forecast:** usual interval, plus the fitted terms, plus the Kaplan–Meier median of the residuals of the class and cohort.
- **Hazard model.** Conditional likelihood of each start against all silences of the same listener that lasted at least as long, ridge 1.
  - *All steps:* 0–1, 1–2, 2–3 or more than 3 s since the others' latest start in the current round. Reference: none yet.
  - *Step 2:* duration of the listener's coda, and time before or after its forecast, piecewise linear with knots at 0, ±0.25, ±0.55, ±1, ±1.6 and ±2.5 s, per class.
  - *Step 3:* the same, with the forecast that knows the offsets.
  - *Step 4:* a partner in the last round or not; time since the others' last start of the last round, in bins with edges at 0, 2, 2.5, 3, 3.5, 4, 4.5, 5, 5.5, 6, 7, 8, 10 and 12 s; time before or after the moment when the others' last interval repeats (starts within 1.5 s are one round), and the mean of both forecasts, each with the knots above and per class; and whether both forecasts lie within 0.25, 0.5 or 1 s of now.
- **Test 3** has separate terms for clear and unclear codas in the current round. When others listen, a next coda that is not clear ends the silence without counting as a start.
