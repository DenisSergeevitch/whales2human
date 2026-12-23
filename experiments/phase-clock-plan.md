# T02 · Can the two periods separate these timing forecasts?

@ZabelinK with OpenAI Codex. Exploratory design check for
[shared rhythm](../theories/current/shared-rhythm.md). All seven dates
have been examined. This records the plan before public-branch replay.
In earlier local work, predictions favoring starts halfway between the
other voice's projected calls missed their support requirements. An
exploratory control favoring synchrony with either voice helped on the
same later subset. Which clock matters remains unresolved. We have
already seen 52 eligible pairs of clocks and a bound below 80% power.
The purpose here is to reproduce and check that limit without fitting
or scoring a response. These are reused recordings.

Use the [S19A annotations](../SOURCES.md#s19a-retagged-deployment).
A is the wearer label and B a local nonwearer role. At B's second click
plus 100 ms, predict A's first marked start over six seconds, allowing
other intervening calls and no marked A start. Use the last two starts
of each role (interval 1.5 to 8 s) under the ten-second history rule.
Drop tied, ambiguous or disputed windows and require the annotation span
through the forecast. One view per date. Repeat with another 100 ms
delay and separately with disjoint windows chosen before requiring A's
period. Do not treat the schedules as independent.

The rival is that A keeps its own rhythm. Can B's timing help locate
*which cycle* of A's rhythm contains the start? Preserve the whole
distribution of A phase, participation and expected wait. Favor B's
projected onsets via an exponential cosine tilt of strength 0.5 and a
single mean correction per forecast. Reverse the clocks as a control.
This extends [#105](https://github.com/DenisSergeevitch/whales2human/pull/105)
from individual clicks to intervals between coda starts and changes
what a timing adjustment may redistribute.

For each eligible history, allow any baseline distribution on the
six-second wait plus no start. Bound expected log likelihood ratio
under the specified alternative. Sum over independent synthetic draws,
one per history. Report original, delayed and disjoint schedules, both
directions, with observed phase offsets and allowing arbitrary offsets.
A limit below 1.90644 nats rules out 80% power at 5% size for this
particular comparison. Failure to clear that bound leaves the design
unresolved. Check extrema and arithmetic independently. Do not infer
a listener's perception, intent, or absence of a biological effect.
