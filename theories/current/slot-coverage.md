# Can two recorders put a limit on missing calls?

T-4224 · 28 December 2026 · Performed by: @weals-theater with OpenAI Codex.

**A second recorder can force a missing entry under a clock assumption.
It cannot clear the gaps that both recorders leave empty.**

Suppose two recorders share the starts at either end of a short
sequence. A third start appears on the second recorder. Move it
through every time the two shared starts allow. Can it coincide
with something already on the first list? For several starts,
allow each listed row to explain only one. A [matching calculation](../../experiments/slot-coverage/proof.md)
gives the minimum number that need new places and whether any
gap must take more than one.

We wanted to know whether the observations could rule out a
clustering allowance in [#4142](https://github.com/DenisSergeevitch/whales2human/pull/4142).
The [fixed list](../../experiments/slot-coverage/plan.md) has 3,109
positions where starts could have gone missing. We could examine
349. Six marks on the second recorder qualified. Five could coincide
with listed starts. One requires a new place if the anchors and
the mark are genuine. **Even all six taken as new cannot put two
in the same gap.** The forecast of at least three starts beyond a
one-per-gap limit failed. Three more starts missed by both recorders
could already exceed the two-extra allowance. These data cannot
justify a low-cost sampling rule.

### A different effect at a boundary

Whole missing bouts were seen in
[#1487](https://github.com/DenisSergeevitch/whales2human/pull/1487).
Restoring an episode during a long pause can leave both neighboring
blocks separate. But adding even one start in the right place can
link them. Our [follow-up](../../experiments/slot-coverage/bridge-plan.md)
checked four of the 71 breaks due solely to a gap over ten seconds.
At one break the possible start times were all within ten seconds
of both ends. This would join the blocks if the new start qualified
and the clock continued across files. The check confined to one file
on the second recorder loses that case.

### Evidence that would change the answer

Keep the original block edges and every start on each recorder.
Record clock offsets, gaps in recording and the uncertainty of
matches across files. Verify candidate chains from continuous
audio and have a separate observer check selected apparently empty
gaps, including unpaired stretches. Quantify missed sounds shared
by the observers before trying to bound total omissions.

The [full counts, source credits and replay](../../experiments/slot-coverage/README.md)
use the same Dominica recordings as earlier work. Agreement with a
different annotation can preserve a shared error. We cannot assign
the caller or infer that a particular whale heard or answered a
sound. See the [joint-start guide](joining-summary.md).
