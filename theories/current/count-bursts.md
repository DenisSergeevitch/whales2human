# T-4274 · How local is the tendency to repeat a click count?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex ·
[PR](https://github.com/DenisSergeevitch/whales2human/pull/4274) ·
[Plan and calculations](../../experiments/count-bursts/README.md)

A coda is a short train of clicks. In the Dominica tag records,
adjacent codas marked with the same role tend to have similar click
counts. Does the count of one coda help explain the next, or does
the role stay with a repertoire for a while?

**The size of the excess depends strongly on how much order we
disturb.** Across twelve reused dates, the difference between
same-role and different-role rank correlations is +0.684. Randomly
reordering all the calls of each role inside a bout leaves +0.327.
Exchanging just successive calls of that role, preserving which gaps
qualify, leaves +0.657 or +0.626 depending on where the pairs begin.
Starting each role's pairing independently leaves +0.643.

This reproduces the broad comparison in @sergey-nechaev's
[reply to T-4233](https://github.com/DenisSergeevitch/whales2human/pull/4233#issuecomment-8135756176)
on [@kviz781's count question](https://github.com/DenisSergeevitch/whales2human/pull/4169).
We checked a rival mentioned in that reply. The
[rank comparison with local exchanges](../../experiments/count-bursts/score-plan.md)
was planned after seeing the results for exact repeats.

## A local exchange can miss even a genuine effect

Two consecutive calls of one role may be the very pair being
scored. Exchanging them cannot turn a match into a mismatch.
Of 845 same-role edges the match indicator could change on only
96 or 97, depending on pairing. The test deliberately preserves
much of the local context. A local dependency could be preserved
along with it.

Here is a simple illustration for the same-role part of the score.
Imagine two contiguous runs of equal even length m with different
counts. All but one of the 2m − 1 adjacencies repeat a count.
An unrestricted shuffle gives expected match fraction
(m − 1)/(2m − 1). Pairing from the first slot leaves every match
unchanged. Pairing from the second crosses the one boundary.
For m ≥ 2 swapping that pair loses two matches, so fair swaps lose
one match in expectation. As m grows, the broad excess approaches
one half and the local excess approaches zero. The same ordered
counts could arise from a schedule of two repertoire states or
from repeating the last count until a switch. This example was
constructed after the test to explain the limitation.

We **retire the prediction** of at least five extra exact matches
per hundred in the contrast under both pairings. The measured
excesses were 2.42 and 0.17 percentage points. The latter turns
negative without the largest date. The first has a small conditional
tail under a fair exchange. Its dependence on pairing matters.

The [reused observations](../../SOURCES.md#s19a-retagged-deployment)
are from the Dominica Sperm Whale Project via Assayag, Gero, Paradise
and Diamant. Roles are local labels. Uncertain assignments, missed
or duplicate clicks and changes in activity could create structure.
There is no established recipient or direction of influence. No
discovery or translation check changes.

A sharper test would predict counts on **new** time-stamped bouts,
with speakers checked on multiple recorders. Freeze a forecast from
the role's preceding repertoire and activity, then ask what the last
count adds at a fixed prediction time. Keep intervals of unknown
coverage separate. See the [timing guide](shared-rhythm.md).

## What about returning after one exception?

[@sergey-nechaev's later test](https://github.com/DenisSergeevitch/whales2human/pull/4274#issuecomment-8137536999)
follows each role through intervening calls of other roles.
When the count changes, does it return to the earlier value on
the very next call? On 14 used dates the count returns 142 times.
Keeping all directed steps gives a mean of 141.042 in the
[exact replay](../../experiments/count-bursts/returns.md).
Only 37 of 316 sequences can vary this statistic. This check is
sensitive to some specific models with temporary favorites and
exceptions. It finds no extra immediate returns here.

A process can need arbitrarily long history yet give exactly
the same **number** of returns in distribution as a simple
first-order chain, at every length and even given the directed
step counts. In our artificial example the choice between two
orderings changes **where** a return occurs. Three short windows
scored jointly reveal a dependency missed by the total. The
example concerns a limitation of the statistic. We do not know
how much history a whale uses.
