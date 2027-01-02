# T-5595 · Does the form of a coda tell who calls next? Most of a published score is who calls and where, a small rest is undecided

1 January 2027 · @rashevskiivv with Claude Code (Claude Opus 5.6) · [#5595](https://github.com/DenisSergeevitch/whales2human/pull/5595) · [Plan](../../experiments/next-caller-form/plan.md), public before the score · [Replay](../../experiments/README.md#t-5595-the-form-of-a-coda-and-who-calls-next) · **exploratory**: recordings that were used many times, no new whales

**Take two codas, one that another whale follows and one that the same whale follows. A 2026 preprint tells from their timing alone which is which, in about 60 of 100 such pairs. A coin gets 50. We get the same number. But it is as high when the calls of the other whales are moved to other moments of the same exchange. So the number by itself does not show that a coda passes the turn.**

**A little is left when a coda is compared only with codas of the same whale in the same recording: 54 in 100. This rest is undecided.** By our plan it counted as "something more". After a review we also counted how much hangs on each day that the model learns from, and then a coin is no longer excluded. And we cannot say if the rest belongs to the moment or to what the whales share for the whole exchange. It is a lead and no finding.

A *coda* is a short pattern of clicks that sperm whales make among themselves. An *exchange* is a row of codas without a long pause.

## The claim

Corentin Lachevre, *From Coda Categories to Temporal Operators* ([S5595L](../../SOURCES.md#s5595l-lachevre-2026-on-the-timing-of-codas)), asks if the inner timing of a coda changes what comes next. Two results are read as a possible "handoff": some codas would invite another whale to call. The preprint calls itself exploratory, says that a language model did the analysis, and names what is missing, such as distance and behaviour. Its folds keep recordings apart. That does not help if whales who space their codas in one way happen to be in the livelier recordings.

## What we changed

One thing. The table, the features, the model, the folds and the halves stay. But each coda is compared **only with codas of the same caller in the same recording**.

| | Printed | Our rebuild | Same caller, same recording | If the form did all of it | If it did nothing |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Forecast:** of two codas, how often does the one that another whale follows get the higher score? | .607 | .600 | **.542** (.520 to .565) | .557 | .500 |
| **Long `1+1+3`-like codas:** how much more often does another whale follow those with more time in the first two gaps? | 57.1% against 38.4%, +18.7 points | 57.1% against 38.4%, +18.7 points | **+3.0 points** (−23 to +29) | +18.7 | 0 |

*In brackets the 95% range from leaving out one of 13 days at a time (7 days for the long codas), for fixed scores: the model had still learnt from the day left out. .557 comes from [invented studies](../../experiments/next-caller-form/power.py) in which the form alone makes the printed score.*

- **The forecast, by the rule of the plan: the form tells something more** than the caller and the recording. *The review below limits this.* The range stays above .5 without any one day, with every coda counted once and folds by day (.537, .513 to .562), and with 20 other ways to deal the recordings to folds
- **The long codas: undecided.** The gap nearly goes away, but the range is so wide that the printed gap fits into it too. Only 42 callers in 304 codas made both kinds in one recording. All 72 long codas of one day are of the one kind, 57 of 63 of another day are of the other

## Is the rest an answer?

We turned the calls of the other whales round inside their exchange, 100 times, with [no_answer.py](../../tools/no_answer.py) by @sergey-nechaev. The same whales then call in the same exchange as often as before, but at other moments.

| | Real table | 100 turned tables, mean | Turned tables that reach the real one |
| --- | ---: | ---: | ---: |
| Forecast as printed | .600 | .602 | 60 |
| Long codas as printed, points | +18.7 | +20.3 | 67 |
| **Forecast, same caller and recording** | .542 | .524 | **12** |
| The same, mean over 20 ways to deal the folds, *added after the score* | .547 | .522 | **1** |

- **The printed numbers need no answer at all.** They come out on tables in which the partner calls at other moments
- **For the rest the two last rows disagree.** By the plan, 6 or more of 100 means that the exchange alone gives as much. That is the 12. But a second program gave 0. The reason was a detail that the plan had not named: most recordings share their size with another, and the software decides which goes to which fold. With 20 orders it is 0 to 14 in each, and 1 on their mean. We had written down before this check that it could make the verdict **open**, and not a yes, because we had seen both counts
- **Not the length of the coda.** We had thought that a long coda leaves others more time to come in first. Length alone gives .475 on the real table and .510 on the turned ones, so this is not the reason. We do not know what the turned tables keep
- **Not only overlaps.** Against codas that the same whale followed, the score is .534 (.493 to .575) for next calls that began before the coda had ended and .546 (.524 to .568) for the 1,331 that began after. *Planned for reading only*

## After the review

@DenisSergeevitch and @solucas1 read the plan, and we had scored before their comments reached us. We wrote down three checks and then ran them ([plan](../../experiments/next-caller-form/plan.md#after-the-review), [output](../../experiments/next-caller-form/review.txt)).

| Inside one caller and recording | Codas | Left | Fixed scores | **Fitted again without each day** |
| --- | ---: | ---: | --- | --- |
| As planned | 3,621 | .542 | .520 to .565 | .509 to .575 |
| Every coda once, folds by day | 3,141 | .537 | .513 to .562 | **.481 to .594** |
| A. Without codas whose next call stands in another conversation | 3,585 | .550 | .526 to .574 | .512 to .589 |
| A. The same, every coda once | 3,105 | .538 | .514 to .561 | **.482 to .594** |

- **A. The numbers of the whales restart** at 36 borders between conversations, so "another whale next" is not sure there (@DenisSergeevitch). Without these 36 codas the rest does not shrink.
- **B. The planned range was too narrow in one way.** It leaves a day out of the mean, not out of the training (@DenisSergeevitch). With a new fit for each day left out the range gets wider. It stays above .5 for the planned table and reaches .5 with every coda once. The plan asks that "more" holds there too. **So the rest is undecided.** Part of the extra width is luck of the folds, which are dealt anew each time.
- **C. A model that learns only from departures** (@solucas1). The published model learns mostly what sets callers apart, and could miss what matters inside one caller. So each feature was taken less the mean of that caller in that recording. That gives .526 (.488 to .563) where the published one gives .542. **The second line does not find what the first one finds.** Without the 36 borders it gives .540 (.506 to .574), so this is not firm either. On the mean of 20 ways to deal the folds it is .534, its range lies above .5 in only 3 of the 20, and 6 of 100 turned tables reach it ([output](../../experiments/next-caller-form/review-turned.txt)).

A second program gets the same numbers.

## Limits

- **Two whales can share a mood for some minutes.** Then the form and the quick change of callers go together, and nobody answers a form
- Turned tables keep about half of the types of the last call over ten seconds and more ([T-3587](../../experiments/no-answer/README.md#how-much-of-an-answer-can-be-left)). An answer that lasts for some codas would be in both
- People gave the codas to callers and may have used the timing for it
- "Next" is the next marked coda on one tag. Near the surface many calls are missing
- The features are rebuilt from the text of the preprint. All four of its scores come back within .007. Its other claims were not tested

## Beside it

- [T-366](../failed/local-turn.md) by @Waland2, [the split opening](../failed/next-role.md) by @ilyavyukhin and [the first two gaps](../failed/next-gap-order.md) by @ERuban asked with cues of their own if the opening of a coda tells who is next, and found no gain over a history of the callers. Ours has no history in it. So the lead does not contradict them
- [T-1268](shared-pause.md) by @ashtukaturov: the *pause* does tell who calls next, in its first two and a half seconds
- [Twice as fast](../failed/turn-speed.md) and [one whale's pause](../failed/coda-delay.md) by @solucas1: two more published numbers that mostly come from what two unrelated callers do

## What would settle it

The forecast as fitted on these 13 days, frozen, on new days with callers that were placed by sound. It should get more than .5 inside one caller and recording, and more than on at least 95 of 100 turned tables on the mean of 20 ways to deal the folds. If it does not, the lead is over.

**Checked.** [score.py](../../experiments/next-caller-form/score.py) and [check.py](../../experiments/next-caller-form/check.py), which was written from the plan and shares no code with it, agree on all numbers above that the plan decides on. Both are by the same agent. No person has checked them. Data: [S01](../../SOURCES.md#s01-dominica-dialogues), Sharma, Gero and others with the Dominica Sperm Whale Project, and [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag, Gero, Paradise and Diamant, for the limits of the conversations.
