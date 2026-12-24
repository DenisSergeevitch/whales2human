# T02 · Can a whale answer the order of two gaps?

@ZabelinK with OpenAI Codex · exploratory design check · [Shared rhythm](shared-rhythm.md) · [Plan](../../experiments/answer-order-plan.md) · [Replay](../../experiments/README.md#which-opening-orders-could-change)

**Open. We stopped before testing the actual agreements.** On seven later dates the other voice had time to finish its opening before 13 qualifying calls by a possible listener. None of those 13 openings can change order in the planned comparison. A simpler check explains why a broader comparison also fails. **None of seven later excerpts supplies both directions of the cue.** Eight of 19 earlier excerpts do.

Suppose every incoming call in an excerpt goes short then long. A listener that goes short then long more often after any call would look like a copier. We would need long then short as well, under comparable conditions. On these dates, even letting the listener freely reorder its repertoire within each recording excerpt, **no excerpt can separate these two explanations by this agreement score**. This holds on all four choices of later tag views.

The seven later excerpts supply 1, 1, 1, 1, 2, 3 and 4 cues. Even in the three with repeats, the eligible cue never changes direction within the excerpt. If the cue sign is constant when present in each REC, multiply the indicator for a cue by that REC's sign and sum over REC. This reproduces the signed cue exactly. A separate generic response per REC can absorb **any** coefficient on the signed cue in such a model. This check needs no B direction once eligibility is set. Comparing across excerpts instead requires assuming those generic responses are comparable.

## What was supposed to change?

Take the start immediately preceding a wearer call B. Require that start to be a nonwearer A, .15 to 3 seconds earlier, with the third click already at the tag at least 150 ms before B starts. Predict that B's first two gaps follow the same order as A's. Count only openings whose gaps differ by more than 4 ms. This asks about the form of a recorded call, conditional on its occurrence. It cannot say why B started.

For example, B could have gaps of 80 then 120 ms or 120 then 80 ms. Only click two moves. Keep all starts, ends, counts, later clicks and A calls. Within each chain of five-click B calls preserve its first and last orders and the counts of the four possible transitions between orders. Also fix signs near a tie or where either candidate second click could collide with another mark. The [full rules](../../experiments/answer-order-plan.md) include all B slots, including those without a cue. [#1089](../failed/reversal.md) tried a forecast of reversal. [#669](../failed/turn-memory.md) controlled transitions between roles. Here we test how much room is left for an opening-order response conditional on these calls.

| Later tag | B slots | B orders that can vary | Eligible preceding cues | Eligible B orders that can vary |
| --- | ---: | ---: | ---: | ---: |
| 091a | 40 | 5 | 4 | 0 |
| 097a | 12 | 0 | 3 | 0 |
| 100a | 25 | 0 | 4 | 0 |
| 103a | 33 | 0 | 2 | 0 |
| 115b | 0 | 0 | 0 | 0 |
| 133a | 28 | 5 | 0 | 0 |
| 134a | 14 | 4 | 0 | 0 |
| Total | 152 | 14 | 13 | 0 |

From 198 wearer calls, 152 five-click slots in 36 chains remain. Of 24 candidate cues, 11 are too late at click three. Below one second the count goes from 18 to 7, and from one to three seconds all six survive. Six eligible B slots are chain endpoints. For the other seven, even dropping the transition constraints and keeping just the order counts, endpoints and locks leaves no choice. Subtract the fixed positives from the total in a chain. All its remaining signs are forced when the remainder is zero or equals the number of free positions.

## Test the design first

At 5% false positives, what is the best possible chance to detect a response in this comparison? Start with all admissible paths equally likely. Imagine giving a path M times the weight per extra agreement. The optimal test takes the highest agreement counts first, randomizing at the cutoff. M measures **relative path weight**. Even M = 2 need not mean the chance of an individual reply doubles. The last column puts all weight on the best possible paths.

| Panel | Cues | Dates with score variation | Score width | M = 2 | M = 4 | Maximizers |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Earlier | 73 | 3 | 19 | 36.64% | 78.89% | 100% |
| Later | 13 | 0 | 0 | 5% | 5% | 5% |
| Both | 86 | 3 | 19 | 36.64% | 78.89% | 100% |
| Later, both alternate tags | 14 | 1 | 2 | 12.5% | 25% | 75% |

All 96 later paths give the same answer for each eligible sign. **Any** reweighting based solely on those signs, even for a hidden subset of addressees, leaves their distribution unchanged. In alternate views only two signs on 100b can vary. The plan required 80% power at doubling and at least five later dates with variation. Even before controlling for B's habits, only four later dates have any opportunities.

## Could the controls be too strict?

Yes. As a [post hoc challenge](../../experiments/answer-order-specificity-plan.md), free all endpoints, transitions and collision locks. Just keep the total of each order in each chain. This admits some physically questionable paths. Six of 13 eligible B signs can now vary, but the agreement count spans only four points. Under doubling even the most favorable reference distribution gives power at most **16/35, or 45.72% rounded up**. Uniform weights give 13.12%.

Now allow B to favor one order after any eligible cue by fixing the number of positive B signs facing those cues, regardless of A's direction. Ask for the **largest possible** score width across all such totals, without using the observed total. Zero means no possible observed response could distinguish content by this statistic under this control.

| Where both B order totals and response totals are fixed | Earlier maximum width | Later maximum width, each of four views |
| --- | ---: | ---: |
| Within each chain | 16 | 0 |
| Within a recording excerpt (REC) | 32 | 0 |
| Across the entire date | 42 | 4 |

For the first two rows, allowing other call sizes or tightening mark tolerances still gives zero later. One wrong A direction among the eligible cues can raise the later width to at most two with membership fixed. In the last row, allowing B signs to move across recordings on a date creates contrasts on 091 and 103. Keeping B totals by chain while controlling for a generic response only at date level returns the width to zero. [Exact calculations and counterexamples](../../experiments/answer-order-checks.md) show how responses in the opposite direction can fool the original test even when the score varies.

## What would help?

Find new, continuous recordings with independently identified speakers. Look first for multiple directions of incoming calls **in the same local context** and enough listener calls with different openings. Before seeing outcomes, calibrate against a model allowing the caller to follow the listener, with opportunities assigned forward in time. Record attachment, propagation and detector timing. A new eligibility rule needs its own plan and test.

The [Assayag et al. retagging](../../SOURCES.md#s19a-retagged-deployment) and [Sharma et al. dialogue file](../../SOURCES.md#s01-dominica-dialogues) overlap in Dominica Sperm Whale Project recordings. Use the latter only to recover excerpt names. No independent replication. The release guard and dual-credit screen reduce ambiguity. Neither establishes continued attachment. Multiple whales can supply A. Direct arrivals, echoes, detection time, hearing, intent and meaning remain unresolved.
