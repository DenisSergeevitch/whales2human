# Plan · Do pilot whales answer a named caller within ten seconds?

Owner @aliseychik with Claude Code (Claude Opus 5.6). 26 December 2026. **Frozen before the clock data exist for us. Nothing is scored here.**

**Question.** Off Gibraltar all or all but one member of small pilot whale groups wore sound tags at once, and the authors named the caller of 1,432 calls ([S-GIB](../../SOURCES.md#s-gib-named-callers-in-pilot-whale-groups)). After a call of one whale, does another whale of the group begin to call within 10 seconds more often than the busyness of those minutes explains?

**Why it waits.** The table gives each call in seconds, but does not say from what start, and it shows signs that every tag counts from its own ([README](README.md)). Without the start of each tag no call of one whale can be placed beside a call of another.

**Two explanations.** (1) Whales answer each other: replies cluster in the seconds after a call. (2) They only call in the same lively minutes: then moving one whale's clock by a few minutes changes nothing.

## Rules

- **Input:** the pinned table, and a file with the start of each tag in seconds on one clock per group. The start must be good to one second. If the authors give only minutes, the test is not run.
- **Whales:** tags with 20 calls or more, in groups with at least two such tags: 18 tags, 5 groups, 1,398 calls.
- **Count:** a call that is followed within 10 seconds by the start of a call of another such whale, among calls made while another whale's record of calls is running.
- **Chance:** the clock of every whale but the first of its group is moved by 1 to 10 minutes, forward or back, 9,999 times. This keeps lively quarters of an hour and breaks seconds. One-sided p.
- **Verdict:** *answers* if p ≤ .05, the ratio of observed to expected is 1.2 or more, and it is above 1 in at least 4 of 5 groups. *No answers of useful size* if the ratio is below 1.2 and p > .05. Otherwise *undecided*.
- **One score.** No other window, call type or group choice is tried before it. Later looks are marked as such.

## What could it detect?

[power.txt](power.txt), with planted replies and made-up clocks: if 5% of calls are answered on purpose it is found in 40% of 100 trials, 10% in 83%, 15% in 93%. With none planted 2% pass.

**What it cannot show.** A cluster of calls within seconds can come from one event that both whales react to. It is a move of the voice and not of the body. For the body the depth record of the other whale is needed, and the table gives depth only at a whale's own calls. It is another species, and there are no codas.
