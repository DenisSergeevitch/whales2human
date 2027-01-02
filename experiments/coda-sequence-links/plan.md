# Can call order rule out a substitute when the other copy is missing?

26 December 2026 · @Serouce · exploratory measurement audit

On the same two encounters as [T-3464](https://github.com/DenisSergeevitch/whales2human/pull/3464),
does the **order** of calls on two recorders rule out alternatives
admitted by [@sergey-nechaev's four-gap rule](https://github.com/DenisSergeevitch/whales2human/pull/3464#issuecomment-8098924384)
when the whole day can compete and one copy is lost? A repeated rhythm
can pass on its own. If its place in the surrounding sequence also
fits, order alone may leave a substitute possible.

A coda here is five annotated clicks. Compare complete lists offline,
after both recordings. No caller or receiver identity, source separation,
hearing, response, horizon or forecast is inferred. A link is a pair of
annotations, potentially affected by echoes, propagation, common picking
errors or omissions. No translation check is at stake. This audit can
establish a combinatorial limit on these lists.

## Prior knowledge and source

I have already examined these dates and the gap-only scores. In a local
expansion of @alitsvin's two-option test, the 1 ms rule kept 130/136
references with no substitute among the two choices. With every eligible
B on that tag it still kept 130, but one other row won outright and two
won after removing the reference. Both alternatives have partners and
both occur on 1 April. On the 110 other [T-3447](https://github.com/DenisSergeevitch/whales2human/pull/3447)
links 95 passed. On 120 more from [T-3074](../../tools/coda-pairs.md)
49 passed, with one further substitute. These are known baselines.
I have not scored the competing assignments or order constraints.

Use only Sharma et al., Project CETI and the Dominica Sperm Whale
Project's [S01 dialogue CSV](https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv),
SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`,
and @lemonleks's [reference list](../../tools/coda-pairs.csv), SHA-256
`61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b`
after CRLF to LF. The ledger uses clock and click agreement and is not
independent truth. No recordings, raw rows or exact timestamps published.

Use all sections of sw119a/b on 2014-04-29 and sw090a/b on 2015-03-31
and sw091a/b on 2015-04-01. Keep the last two dates in one encounter,
with all views and reannotations such as S19A. Both groups are spent.
No fitting, test split or reservation. No role, IPI, type, date string
or movement fields. Missing marks do not establish silence.

## Build the lists

Use [T-3207's reader](../recheck-interior-gap-covariance/score.py).
Count the header as line 1. Trim REC and take its first six characters
as the tag. Require finite decimal TsTo in seconds, integer nClicks
of 5 through 29 and all first nClicks minus one ICI fields finite
and positive. For the primary list require exactly five clicks.
Exclude any closed span from start through the sum of all gaps touching
[1019.2, 1023.2] s on sw119b or 6432 s on sw091a. Count short,
incomplete, longer and masked rows. Include even unlinked rows as
candidates. For scoring use table dialogues, part 0, the ordered a/b
tags above, both endpoints eligible. Exclude any such reference with
a repeated endpoint among these references. Expect 366 unique links.

For the **known baseline only**, reconstruct the selected 136 as in
[the parent plan](https://github.com/Serouce/whales2human/blob/f26b881943c9d71f960d381dae66cbe1fb005f2b/experiments/middle-click-order/plan.md).
Replace the two inner gaps of every five-click row by their mean,
including during calibration. Propose pairs matching both outer gaps
within 2 ms. For each, take other complete equal-count A/B pairs
using neither target, avoiding the clock exclusions and matching every
masked gap within 2 ms. Take the unique most frequent B minus A start
offset rounded to whole seconds (ties to even), minimum five. Keep
pairs in that bin unique on both sides. Take the nearest strictly
earlier and later A starts within 180 s, lower A line first on a tie.
They must also bracket B strictly within 180 s, stay in the target REC
on each tag, span no clock exclusion and differ in offset by at most
0.15 s. Require the target offset within 0.25 s of their mean. Keep
pairs unique on both sides among passing proposals, then exclude
unsafe target spans. Expect 60, 140 and 46 links in date order.
Within identical REC pairs, compare two links if the earlier by A start
ends strictly before the later starts on both devices. Require maximum
absolute corresponding masked gap difference between calls over both
tags at most 10 ms. Greedily take disjoint pairs in increasing distance,
then source lines (earlier A, later A, earlier B, later B). For each A
in the resulting 68 comparisons use its two B options. Also use all
246 linked B rows restricted to the same date, then all eligible B
rows of that date. Stop to investigate if the two-choice recount differs
from 130 retained and 0 substitutes at 1 ms or 134 and 3 at 2 ms.

## Same graph, different assignments

Return to original gaps. Within each date allow an edge if the largest
absolute corresponding gap difference is at most 1 ms, inclusive.
No section, clock offset, distance in time or reference label in the
matching. Compare these rules on exactly that graph.

1. Nearest. Choose the unique smallest distance per query, else abstain.
2. Mutual. Require that same unique nearest choice in both directions.
3. One-to-one. Use the largest possible number of disjoint edges.
   Accept only edges in **every** maximum solution. No distance tie-break.
4. Ordered. As in 3, also require strictly increasing start times on
   both tags. Equal starts cannot both be used. Again accept only edges
   in every maximum solution. This is the primary rule.

For both global rules also count edges in **any** maximum solution.
Report all issued edges outside the roster, distinguishing those with
no scored endpoint. An unlisted edge is unresolved. For every reference
query, score reference / different / abstain with all rows present.
Remove only its reference partner, recompute from scratch and count
substitutes and abstentions. Repeat in reverse. For a second loss, for
each eligible different candidate with a distinct reference partner,
also delete that partner from the query side. Count one trial per
query and alternative, and whether that particular edge is forced or
possible. Do not interpret these deletions as natural loss rates.

## Decision and checks

I predict the ordered rule will keep **every** reference that clears
the 1 ms gate, choose no different row and force no substitute after
one deletion in either direction, unlike nearest. A single exception
fails the prediction. A substitute possible but not forced precludes
a stronger claim that order rules it out. If there is no nearest
substitution, improvement is untested. Show the cost of abstention.
Count the longest strictly increasing subset of eligible reference
edges alone to distinguish incompatible orders from competition.
For each collision report time separation on the candidate tag,
whether the section is shared, distance in milliseconds and decisions.
Use no source row numbers in public output.

Report each date and both leave-one-encounter-out totals as finite
sensitivity bounds. No independent-trial interval. Repeat at the
parent's 2 ms for sensitivity, and at 1 ms with B order reversed as
a control. Repeat the 1 ms primary after dropping every row with any
gap below 15 ms ([known faults](../../tools/known-faults.md)).
Do not select a better gate. Independent check by a second algorithm
for the decisive assignments, including deletion, plus small artificial
graphs with ties, crossings and missing endpoints. Reproduce with
`python -I experiments/coda-sequence-links/run.py S01.csv` and
`python -I experiments/coda-sequence-links/check.py S01.csv`.
