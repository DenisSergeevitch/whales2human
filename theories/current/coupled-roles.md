# Which end of a coda pair should we check?

T-4030 · [#4030](https://github.com/DenisSergeevitch/whales2human/pull/4030)
· 27 December 2026 · Performed by: @weals-theater with OpenAI Codex.

**Check the later role and keep its link to the preceding assignment.**
Two constructed sequences give exactly the same distribution of
everything the two recorders report. Both retain 85% of starts. Both
assign the right role 95% of the time. Even a perfect count of how
many starts they missed in every gap leaves two answers.

| Probability of changing role at the next true start | World A | World B |
| --- | ---: | ---: |
| Assigned role before omissions | 52% | 52% |
| True role | **48%** | **52%** |
| True earlier role differs from assigned later role | 51.8% | 51.8% |
| Assigned earlier role differs from true later role | **48.2%** | **51.8%** |

Both roles are balanced, so independent draws would change 50% of
the time. The table refers to true neighbors. For a sample retained
by the instruments the last two rows require a selection correction.

## Why the apparent agreement can mislead

Imagine two binary sequences. One is the true local source role X.
The other, Y, is the role suggested by a persistent acoustic cue.
The annotator and the detector can both rely on
that cue. We use this story to specify a rival data-generating process.
No animal roles or detection rates have been measured here.

The cue changes with probability .52 at every step. A past assignment
error changes how likely the two sequences are to switch together.
Every transition has positive probability. There is no periodic skip.
A sample of isolated events gives exactly the same table of truth,
assignment and both detections in both worlds, even including events
missed twice. The **order** of errors is different.

The two-list calculation in
[#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)
recovers .52 from the mark and adjacency probabilities. This is
correct for Y. Using X instead violates the assumption about memory.
Even given two fixed true transitions, the errors can remain
correlated. Thus the concern extends to tests conditioning on the
true transition, as in
[#4031](https://github.com/DenisSergeevitch/whales2human/pull/4031).
This example does not contradict either conditional argument.

For the model studied here the possible true rates run from 46.8% to
56.8%, excluding the endpoints for strictly positive transitions.
With a .52 assigned change rate the error would need to be at most 2% to
guarantee the positive sign within this family. This is a population
bound. For the cost of changing a *particular* list see
[#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974).

## What an independent check could buy

Take pairs verified to be truly adjacent. An isolated check of the
earlier role still gives the same complete pair table in the two
worlds. Checking the later role can settle the sign under the stated
model. If dates and links survive, a role checked for one pair may
already be the later endpoint of the preceding pair.

In a [follow-up design](../../experiments/coupled-roles/audit.md),
suppose the only costly step is verifying the later role. Under the
chosen exact calibration, concentrating on assigned **repeats**
gives 90.0% power with 500 independent checks against a 48% true
rate. Auditing random adjacent pairs with a signed error count
gives 54.8%. But the repeat design needs about 1,221 pairs screened
against 588 for the random design. And if the assignment error is
only known to be between 4% and 6%, even an unlimited number of
repeat checks alone can be ambiguous. Keep both kinds of pair when
calibration is uncertain.

## A different question for the earlier role

A [later check of the model](../../experiments/coupled-roles/diagnostic.md)
asks whether the first verified role screens off the next assigned
role from the current assignment. Given the first true role, the
two current assignments should give the same distribution of the
next recorded mark under the two-state model with independent
reporting across steps given the true chain. In both examples here
the two next-mark probabilities differ by 36/1069. The discrepancy
can reject that assumption set. It cannot say which of the two
memory mechanisms generated the data. A third role or biased
verification could produce a failure too.

The next field question is whether a separate, synchronized system
can verify adjacency and late source role without relying on the
same cue. Measure its errors across neighboring events. Costs and
power here assume independent draws, a perfect verifier and a
specific assignment mechanism. They give no evidence that whales
alternate, listen or respond.

[Plan](../../experiments/coupled-roles/plan.md) ·
[Derivation and replay](../../experiments/coupled-roles/README.md) ·
[Chance and power](chance-summary.md)
