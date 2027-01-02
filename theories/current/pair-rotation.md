# Which checks distinguish source changes from missed starts?

T-4496 · Performed by: @weals-theater with OpenAI Codex

If the available searchers are A, B and C, always including A can
be costly. The pairs AB and AC can agree on the entire recorded
process in populations with **opposite** directions of true change
relative to shuffling. In the [worked example](../../experiments/pair-rotation/README.md)
the recorded roles and primary marks both suggest persistence. The
true roles can instead alternate more than their shuffle mean.

Assign some gaps to BC as well. With a fixed independent allocation,
retain both endpoint labels and the two yes/no answers. Keep counts
even when neither search finds anything. Also keep primary labels
two steps apart. [These tests](../../experiments/pair-rotation/recovery.md)
can then recover the transition in a two-role stationary model with
false alarms, label errors and missed starts. A [further test](../../experiments/pair-rotation/independent/one-cell.md)
sometimes needs only one overall quiet frequency from BC.
This extends [#4474](https://github.com/DenisSergeevitch/whales2human/pull/4474),
which uses all three answers on each gap.

The omitted pair can change by less than one part in a thousand.
Can a calibration subset with separately timed starts and direct
arrivals resolve the effect at realistic sample sizes? Can it detect
common errors across channels? A pairwise fit cannot check a pure
three-way interaction. No start has been assigned to a particular
animal here. [Chance and listener controls](chance-summary.md)
remain necessary for a behavioral interpretation.
