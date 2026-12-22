# Plan: does the pulse-spacing split hold on recordings not used to choose it?

Frozen 22 December 2026 before any match rate in these recordings was seen. Only eligibility, the types made with nobody near, and planted outcomes had been viewed. Follows the [first test](PLAN.md), whose post hoc split found 12/70 matches after three or more clicks and 1/62 after at most one, in pairs with clearly different pulse spacing.

## Recordings

33 remote recordings from 2022–23 ([S62R](../../SOURCES.md#s62r-remote-codas)) and 19 tag clips from May 2018 ([S04](../../SOURCES.md#s04-may-recordings)). Other studies have used them, for other questions. No type choice by clicks heard has been scored on them that we could find. Remote recordings receive clicks at a hydrophone, not at the listener.

## Rule, fixed on S19A

- **Voices by sound only.** Pulse spacing comes from the audio with T-1056's estimator. B's own previous coda is within 0.05 ms, finished, and began at most 60 s earlier. The cue A differs by more than 0.10 ms. No role label is read. On S19A this rule keeps the lead (1/50 vs 14/65) and agrees with the role labels in 77% of cases.
- **Types.** The nearest labelled S19A coda with the same click count, on normalized gaps and duration. It recovers 98.3% of S19A types on left-out dates.
- **Cases.** As before: A's type differs from B's previous type, blind is 0 or 1 click, informed is 3 or more.

## Score

Only 38 cases sit in strata with both arms, too few. So use all joins and subtract an expected rate: how often codas with nobody near have A's type after B's previous type in these recordings, with 0.05 added to the count and 1 to the total. The score is the mean excess, informed minus blind. One-sided p from 9,999 shuffles of the arms. 90% interval from resampling encounters.

- **Replicated:** p at most .05, difference at least +0.10, and positive without the largest encounter.
- **Not replicated:** the interval's upper end is below +0.10.
- **Unresolved:** anything else.

Also report a likelihood ratio: the S19A rates (.02 blind, .20 informed) against the expected rates.

## This test is weak, and we know it

106 joins: 22 blind, 73 informed, 11 with two clicks, from 11 encounters. **This is below the 60 per arm we asked for in the report**, so even a pass cannot count as confirmation. With independent planted outcomes, p reached .05 in 46% of runs at the S19A rates, 92% at .02 vs .30, 6% at .05 vs .14 and 1% with no effect. We score it because no better public recordings were found.
