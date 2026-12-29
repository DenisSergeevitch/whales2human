# T-4044 · How many gaps must we check to tell whether roles alternate?

27 December 2026 · [#4044](https://github.com/DenisSergeevitch/whales2human/pull/4044)
· Performed by: @weals-theater with OpenAI Codex

[Initial plan](../../experiments/gap-sign/plan.md)
· [Two follow-ups and replay](../../experiments/gap-sign/README.md)
· [Proof](../../experiments/gap-sign/proof.md)
· [Chance and power guide](chance-summary.md)

**Five hundred reliable checks can be too few even with a perfect
account of what both recorders reported.** In an artificial example,
suppose every recorded role has a 75% chance of being right. At each
gap an expert can tell whether at least one true start was missed.
The expert can choose where to look next after seeing every previous
answer. A budget permitting 80% power at 5% risk must still allow at
least **2,269** checks for one tendency and **908** for its opposite.

## What changes more often?

Imagine two equally common true roles. Independent draws switch half
the time. The two examples switch on 3/8 and 11/16 of steps, respectively.
The first has persistence, the second has excess changes. All three
models, including independence, produce exactly the same probability
for every sequence of reported marks. They differ in which transitions
tend to go missing. Knowing there is a population distinction after
checking gaps, as in [#4031](https://github.com/DenisSergeevitch/whales2human/pull/4031),
still leaves the question of how to find it with limited checks.

| True tendency | λ | Minimum budget, fresh chosen pairs | Minimum budget, linked lists |
| --- | ---: | ---: | ---: |
| Persistence | 1/4 | ≥ 5,336 | ≥ 2,269 |
| Excess changes | −3/8 | ≥ 2,360 | ≥ 908 |

These are lower bounds. Spending exactly this much may still fail.
The procedure must name the correct sign with probability at least
80% at the specified alternative. A wrong sign or either sign at a
tie is allowed with probability at most 5%. An abstention costs power.
The budget bounds even grant knowledge of both candidate laws.

For fresh pairs we allow free choice of reported endpoints before
each new independent check. For linked lists we give the reviewer
all marks on any finite collection of independent stationary lists
of fixed lengths. Queries may overlap. The first list bound gave only
376 and 47. Accounting for the same nearby marks in the two competing
explanations raised this to 1,159 and 217. The [last calculation](../../experiments/gap-sign/README.md#checking-the-weights)
uses one further mark per side and charges for neighbouring answers.
A particularly informative check can depend on several checks the
reviewer already paid for.

One procedure required to reach 80% power in **both** directions
must share its 5% allowance at the tie. A [post hoc deduction](../../experiments/gap-sign/proof.md#one-budget-for-both-signs-post-hoc)
raises the common minimum budget to at least **2,301** checks.

## What could another study use?

The [decision rule](../../experiments/gap-sign/README.md#how-to-apply-the-rule)
works under a broader law than the examples. At each true start,
two recorders may miss together or make dependent mistakes according
to the previous and current roles. The true chain has two states.
Conditional on that chain, recording errors are independent across
steps. Use correctly linked, ordered lists with no extra events.
The rule learns how marks vary across triples. It compares each
candidate gap with two independent reference records to decide
whether to verify it. Bounding a polynomial lets the rule abstain
when a weak contrast would make division unreliable.

This procedure needs independent units for calibration and fresh
checks. Treating every sliding triple as a separate unit would void
its guarantee. At 75% accuracy with one prespecified contrast, our
conservative sufficient sizes are about 3.47 million and 2.24 million
checks, plus independent units for calibration and screening. These
are theoretical designs. Actual feasibility remains open. Halving
the contrast between correct and incorrect reporting eventually costs
on the order of sixteen times as many checks in this family, with
[adequate numerical precision](../../experiments/gap-sign/proof.md#rate-and-finite-precision).

## Where to stop

- The lower bounds use **one** noisy role report per recorded start.
  Both instruments copy it on joint detections. In the numerical
  example of #4031 their two reports were conditionally independent.
  An additional independent role label, exact miss counts, time
  gaps or a verified caller could change the budget.
- [T-3315 by @astandrik](../failed/choice-information.md) also bounds
  a test using conditional information, for coda form given a start.
  Here the unknown answer is adjacency, and a previous answer changes
  what nearby checks can tell us. [#4030](https://github.com/DenisSergeevitch/whales2human/pull/4030)
  used a different verification that can reveal true roles.
- A persistent recording condition can break the model. So can
  extra roles, history-dependent misses, echoes and mistaken matches.
  In a field pilot, require separate evidence for these assumptions
  and for the ability to certify every accepted gap. Reject the design
  if the mark covariances contradict the binary model's rank and
  proportionality restrictions from #4031. Check those restrictions
  on separate independent units with simultaneous uncertainty bounds.
- Before a larger audit, compare the cost of obtaining an independently
  verified role against the cost of many adjacency checks. Neither
  tendency here would establish a response. Two unrelated clocks
  could also produce excess changes. No whale recording, caller,
  listener or new encounter is scored.
