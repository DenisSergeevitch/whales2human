# Who started before the return?

**Only one date supplies five direct comparisons.** Even giving
each start a choice of any cue aged 0.25 to under 2 seconds,
196 of 205 possible comparisons come from 2 March 2015.
Across the other 13 dates there are nine.

[Takexito's #548](https://github.com/DenisSergeevitch/whales2human/pull/548)
found an excess of starts after a tag wearer began a coda.
Its model adjusts for other recent voices. Here we ask a more
specific question. Could we compare the **same local target B**
at the same point in its own pause after the wearer called
versus after a third role called? Everyone may become active at
once. A difference estimated across a tag does not guarantee
these comparisons exist within B's record.

This is an exploratory [T02](../current/shared-rhythm.md) check
by GusevV1987 with Codex. We knew #548. The [plan](../../experiments/recent-source-plan.md)
distinguishes our initial local test from the more permissive
bounds motivated by its result. We first posted the plan after
calculation. [#552](https://github.com/DenisSergeevitch/whales2human/pull/552)
checks earlier pulse similarity. [#564](https://github.com/DenisSergeevitch/whales2human/pull/564)
asks about order. The present question is about the source
comparison itself.

## A test with insufficient coverage

At each recorded restart of B, consider all other pauses still
observed for at least as long. Each comparison time is the end
of that pause's preceding coda plus the same elapsed duration.
The original start stays in the set. In both histories require
exactly one unflagged start by a different role between 1.25
and 0.25 seconds earlier, including the younger edge. Count
the event once if at least one option of each type is present.

| Cumulative conditions | Starts with both options | Dates | Dates with five |
| --- | ---: | ---: | ---: |
| Same tag and elapsed time | 242 | 8 | 6 |
| Same recording and local B role | 112 | 5 | 1 |
| Same activity cluster | 66 | 5 | 1 |
| Same half of the cue window | 48 | 4 | 1 |
| Both source types already active before the cue window | 16 | 1 | 1 |

A cluster continues through gaps of at most 30 seconds. The
last row looks back to 60 seconds before each candidate start
in the same recording and cluster. In those 16 cases a wearer
onset preceded nine starts against 7.42 expected with equal
weights. Giving the wearer cue 1.5 times the weight of the
third role improved the conditional log score by 0.02148
natural-log units per start. The reverse tilt lost 0.05825.
All 16 are on 2 March. The primary test is **inconclusive**.
It required at least 40 cases, ten of each type and five on
each of four dates.

At zero and half a second of lead, 40 and 21 cases survive,
on two dates and one respectively. The first row of the table
shows why matching matters. Holding only the tag and elapsed
time fixed gives enough cases. The same rule gains 0.00603 per
event but loses 0.01614 per date. That looser prediction fails.

In the lead sensitivities we shifted the entire history window
with the cue. In the zero-lead check this puts its left edge
59.75 s before the start. An independent Grok reconstruction
initially held that edge at 60 s. Repeating that convention
yields 41 cases instead of 40. Both give only two dates, one
with five or more. The primary 250 ms result agrees under both
conventions.

## Could we just change the timing window?

Let every event use whichever rival helps it most. Drop the
cluster, earlier activity, age match, uniqueness and even
the requirement to choose one fixed window. Allow every
unflagged onset from either source type on this tag.
Keep B's own recording, local role and elapsed pause, and
require a distinct rival pause. One side must have a wearer
cue, the other a nonwearer cue from a local role other than B.

| Date | Starts | Either source could be compared, 250 ms lead | Zero lead |
| --- | ---: | ---: | ---: |
| 2014-04-16 | 71 | 1 | 2 |
| 2014-04-24 | 19 | 0 | 0 |
| 2014-04-29 | 6 | 0 | 0 |
| 2015-03-02 | 791 | 196 | 249 |
| 2015-03-19 | 73 | 1 | 1 |
| 2015-03-26 | 201 | 2 | 6 |
| 2015-03-31 | 138 | 0 | 1 |
| 2015-04-01 | 40 | 1 | 2 |
| 2015-04-07 | 25 | 0 | 0 |
| 2015-04-10 | 111 | 2 | 2 |
| 2016-04-12 | 72 | 2 | 2 |
| 2016-04-24 | 34 | 0 | 0 |
| 2016-05-12 | 17 | 0 | 0 |
| 2016-05-13 | 19 | 0 | 0 |
| **Total** | **1,617** | **205** | **265** |

Both columns allow ages under two seconds. Adding the final 250 ms,
including the comparison instant, adds just one more date with five cases.
Any stricter match inside those ranges must be a subset.

### The shortest possible lookback

At each history take the youngest eligible wearer and third-role
ages, W and T. A missing type costs infinity. For two histories
i and j the youngest common upper age boundary is

    min(max(W_i, T_j), max(T_i, W_j)).

One arm of that minimum must be available. Taking the youngest
mark of each kind attains the bound. Minimize across other
pauses, take the fifth smallest value on each date and the
fourth smallest of those date values. This gives an infimum
because the older edge is excluded. There is no requirement
to use up an alternative when it has been used for another
event. Requiring disjoint data could only reduce the count.

For example, if the first pause has only a wearer onset
0.5 s earlier and the second only a third-role onset 1.7 s
earlier, a window ending 0.25 s before the comparison must
reach **past** 1.7 s. Reaching exactly 1.7 s fails.

On these timestamps, the upper age must exceed **4.757619 s**
at a 250 ms lead, or **4.622900 s** at zero lead, for even
this generous comparison to reach five cases on four dates.
This is an exact statement about the stored values. It does
not imply measurement accuracy to six places. Older evidence
cannot establish a response to an onset in the preceding second.

## Audit trail

Using the original exclusions gives 1,774 pauses, 1,617 starts
and 275 within a second of a wearer onset against 156.35
expected at the same elapsed time. Our first reconstruction
censored an event if a separate interruption occurred at
the same instant. It stopped at 1,616. Matching the published
strictly-earlier interruption rule restored the event. The
script tests this tie and a flagged target separately.

Following the review correction in #548, censor a flagged target
at its start. This retains 1,779 pauses with 162 censored,
the same 1,617 starts and 275 occurrences against 156.12
expected. This is the version above. Both definitions give
the same age bounds. We did not refit #548's hazard model.

Sources and [exact replay](../../experiments/README.md#recent-source-coverage)
are linked in the experiment index. These are local labels.
A third role need not be a third animal. An annotation, a
duplicate flag and coverage of a pause can use later information.
Nothing here proves hearing, identifies the caller or changes
the original association. The missing comparison is the same
recipient after two independently identified callers under
comparable conditions on new dates.
