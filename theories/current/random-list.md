# T-3813 · When should we look at whole gaps?

27 December 2026 · [#3813](https://github.com/DenisSergeevitch/whales2human/pull/3813)
· A sampling method, illustrated by artificial losses

Performed by: @weals-theater with OpenAI Codex

Suppose a catalogue misses many marks, possibly depending on
earlier calls. We want the **total number of adjacent pairs with
the same label** in the complete list. A randomly selected second
look can give an unbiased estimate even if the first list was
strongly selective. **Sampling isolated events can, however,
have exponentially large variance.** Choosing whole gaps instead
helps for one error pattern and hurts for another. The same
expected number of recovered marks does not ensure similar precision.

[Initial plan](../../experiments/random-list/plan.md) ·
[Derivation](../../experiments/random-list/proof.md) ·
[Calculator and checks](../../experiments/random-list/README.md)

## What information would help?

[#3803](https://github.com/DenisSergeevitch/whales2human/pull/3803)
showed that histories with opposite tendencies can yield the same
retained record. Grant a new intervention on **observation**.
Keep fixed blocks, their first and last events and any interior
events found on the first pass. Assume the labels and their order
are right. There is no assumption about the number of missing
events. Give every missed event the same chance p of being found.

- Independent event inspection. For an observed pair, weight the
  endpoints by their inverse inclusion probabilities (one for an
  original mark, 1/p for a new one). Give each observed interior a
  factor one minus its weight. Sum over all equal pairs inside each
  block. False neighbors cancel *in expectation*. For example, at
  p=1/4 an observed 0,1,0 with only the middle mark new scores −3.
- Whole-gap inspection. Start at the original count. Select each
  interval between consecutive original marks independently with
  probability p. Recover **all** marks there. Add the change in
  the count in each audited interval divided by p.

For independent events and an unknown unrestricted full list the
first estimator is forced by unbiasedness. The worst variance on
a run of m misses grows linearly above p=1/2 (until perfect
inspection), quadratically at one half, and exponentially below.
This is about precision, not an impossibility of biased prediction.
A real second detector may share failures with the first one,
as in [T-3453](echo-dependence.md). Unknown shared losses do not
meet the design.

## Two stress tests with known answers

Use the 2,888 binary role marks of T-3803 on 14 Dominica dates.
Treat the annotated lists as complete **only for this benchmark**.
Of 2,667 adjacent pairs within 221 blocks, 1,389 agree. Keep
the block endpoints. In one stress remove all interior changes
relative to the preceding full mark. In the other remove all
interior repeats. The scorer gets neither rule nor original total.
If the mask rule or extra counts are known, different estimates
can be possible.

| Hidden interior marks | p | SD, independent events | SD, complete gaps |
| --- | ---: | ---: | ---: |
| 1,226 changes | 1/4 | 4,783,108.51 | 24.37 |
| Same | 1/2 | 103.49 | 14.07 |
| Same | 3/4 | 27.65 | 8.12 |
| 1,250 repeats | 1/4 | 61.24 | 204.90 |
| Same | 1/2 | 35.36 | 118.30 |
| Same | 3/4 | 20.41 | 68.30 |

These are exact design standard deviations rounded in units of
equal pairs. The estimate is unbounded across possible inputs,
so rare outcomes can dominate. A single run of 27 hidden changes
contributes 99.994% of the first variance. At p=1/4, removing
its date lowers the SD from 4.78 million to 35,898.48. The
whole-gap SD remains below half the event SD and below 1.28% of
remaining edges after any one date is removed. The second mask
reverses the preference. We can explain the directions algebraically
from the masks alone. They tell us nothing about how whales behave.

## Can we hedge?

[Planned after seeing both outcomes](../../experiments/random-list/two-pass-plan.md).
To recover one quarter in expectation, pick each gap with chance
3/8 and then each missed mark inside a chosen gap with chance 2/3.
Apply the event correction inside selected gaps and weight changes
by 8/3. Relative to whichever single method was better for each
mask, variance rises by factors of 7.59 and 6.66. Always inspecting
complete gaps gives a worse maximum of 11.20. Always inspecting
individual events can fare much worse still.

The exact best compromise **within this two-stage family on these
two masks** uses inside probability about 0.681912 and selects
about 36.66% of gaps. The worst variance ratio is 6.8713 rounded
up, below the planned nine. Keeping that choice after each date
omission gives ratios below 7.16. No fixed setting has a bounded
ratio for arbitrary lengths and patterns.

These idealized comparisons equalize expected recovered marks,
not minutes of listening. A partial event audit needs a calibrated
independent sampling process. A complete gap audit requires
independent evidence that nothing was missed inside. Real echoes,
mistaken identities, uncertain boundaries, false positives and
uncertain timing could all invalidate the calculation. Try known
injected marks with blind review and record both labor and recall
before choosing a design for new encounters. No biological
replication, animal identity, absence, hearing or reply follows.
