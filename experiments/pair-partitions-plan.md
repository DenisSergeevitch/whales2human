# Can repeated followers distinguish two pairs from one speaking order?

T02 · @rtalyutin with OpenAI Codex · exploratory challenge on spent S19A data

Keep the [original question, release, split and one tag per day](returning-partner-plan.md).
No new recordings. Never pool the seven additional dates with development.
The first public commit mirrors a local study. Before this extension we
know all earlier scores including the 111 previous-follower hits, 103
opening-rule hits and the [frequency diagnostics](returning-partner-checks.md).
Review of those rows already found 58 hits on clean two-role alternation
and 35 on three-role order. A rule picked after that review also gets 111.
If there was one intervening mark between X and A, take the recent role,
otherwise take the older. Report both the agreement and the date-weighted
comparison, preserving the original eligibility which depends on F.
This describes a competing explanation, not a prospective test.

We have seen per-tag role coverage. No selected later group contains
four labels. We know [#282](https://github.com/DenisSergeevitch/whales2human/pull/282)
found interleaved hits compatible with one cycle, [#490](../theories/current/three-role-order.md)
tested repeated trios and [#176](../theories/current/alternating-voices.md)
tested pulse consistency for two roles. The following diagnostics have
not yet been scored. They cannot change the original verdict.

## Does the last follower add anything to fixed transition counts?

Sort raw starts within each Tag/REC/Bout. Break at gaps over 4 s.
Remove every start in a time tie and break on both sides. Work in each
resulting run. Treat each role A separately. Between successive visits
to A take the intervening marks as a block. Ignore unclosed ends.
An empty block breaks the chain. Retain chains of at least three
consecutive nonempty blocks. These are onset-order diagnostics, with
no retrospective choices of recipient and no claim about exposure.

Measure how often two neighbouring blocks start with the same role.
Under a uniform shuffle of complete blocks between A's, every original
adjacent directed transition is retained, including transitions inside
blocks. The expected repeat fraction for n blocks with counts n_i is
sum n_i(n_i-1) / (n(n-1)). Compare observed and expected over adjacent
block pairs, weighted by number of comparisons within day, then equal
days. Report invariant chains separately. Use only mixed chains for
the informative contrast. Show the sign by date and omit the largest
date. This comparison is descriptive. It has a different denominator
from the 144 forecasts, and does not preserve the time gaps.
A gain of at least 5 points with 30 mixed-chain comparisons across
four dates, positive after deleting any date and on separate replay,
would warrant testing local persistence on new records.

## Can two pairs be distinguished from an eight-start order?

On the same runs take every eight consecutive marks. Keep exactly four
labels each occurring twice. Enumerate all three partitions into two
disjoint pairs. A partition fits if the projection onto each pair
alternates (A B A B or B A B A) and the two first-to-last spans overlap.
Count zero, one, two or three fits. A repeated common cycle A B C D A B C D
fits all three. Count only exactly one fit as distinguishable under
this definition. A unique fit alone cannot demonstrate two conversations.

Compare to all distinct eight-label orders with identical first and last
label and identical directed adjacent transition counts, weighted uniformly
over those orders. Count windows with no variation in uniqueness under
that control. Also retain earliest non-overlapping eligible windows,
greedy by time within run. Print all eligible source lines with --cases.

Pulse audit on all windows: all initial three IPIs per mark must be
positive, not 65535, and span at most 0.10 ms. Require medians within
0.10 ms for a repeated label and separated by at least 0.25 ms for
any different labels. Report losses. A lead for a new study needs at
least 20 disjoint eligible windows across three dates, a positive
excess of unique fits over control after leaving any date out and at
least one unique fit passing the pulse audit on each of two dates.
Below support, report insufficient coverage. Never infer absence of
parallel exchanges, identities, causality or the meaning of a call.
Verify both diagnostics independently from the pinned CSV.

## Diagnostics added after counting

We saw 104 repeats over 209 comparisons in 47 mixed chains on just two
dates and four unique partitions in 15 windows. No promotion from these
checks. One all-distinct chain is mixed but always produces zero repeats.
Report the mixed result as specified and a sensitivity excluding that
chain. To test local drift use each consecutive triple of followers in
mixed chains, comparing whether the last matches the middle vs the first.
Keep both or neither. Also remove each Tag/REC/Bout in turn and check
the range of the original date mean over deletions that preserve support.
Report losses of dates. No new sample or time cutoff.
