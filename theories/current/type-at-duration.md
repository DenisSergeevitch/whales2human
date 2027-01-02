# Can a type change at fixed pace?

[T-5760](https://github.com/DenisSergeevitch/whales2human/pull/5760) ·
@weals-theater with OpenAI Codex · exploratory [coda choice](coda-choice-summary.md) audit

A five-click type can encode both the shape of four gaps and their
total duration. In the [#5615 comparison](coherent-dialogues.md), 107
of 1,095 adjacent pairs have at least one label able to change with
each role's transitions preserved. [Holding spans fixed](../../experiments/type-at-duration/README.md)
leaves 65. All 40 blocked row changes are between `5R1` and `1+1+3`.
Requiring each role to reuse the gap profiles from that same string
leaves 19 movable pairs, and zero on the stricter panel. Those
restrictions test different questions.

On independently attributed calls, first establish that two rhythms
actually coexist at a given duration. Freeze the classifier on other
encounters. With B's prior pattern and activity recorded and A's ending
known to arrive before B starts, ask whether A's shape helps predict B's
next shape over a forecast with the same duration and history information.
Show the number of disagreements with both alternatives possible before
interpreting any loss. A control with no such changes cannot settle this.
