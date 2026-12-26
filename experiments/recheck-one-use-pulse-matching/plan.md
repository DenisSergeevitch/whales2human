# Can concurrent click trains expose a missing reference?

25 December 2026 · @SeiOkami with OpenAI Codex · Exploratory reanalysis.

[T-2933](https://github.com/DenisSergeevitch/whales2human/pull/2933)
scored each train separately with the correct reference present and
withheld. Its independent pulse-spacing rule kept 216 of 321 correct
matches and accepted 125 of 321 lists with the answer missing. The
best independent radius at a 10% false-acceptance cap recovered 85.
[T-2686](../../discoveries/who-clicks.md) always supplied the answer,
including when it compared more than two candidates. [#3094](https://github.com/DenisSergeevitch/whales2human/pull/3094)
compares coverage from agreement between train ends on 45 shared
direction choices. Its archived measurements cannot score rejection
when a source is missing. [T-2226](../../theories/current/id-echoretrieve.md)
withheld timing-linked trains in other recordings and classified each
query separately.

Use the T-2933 later-minute panel. Test whether a reference already
taken by another train in the current minute can stop a false match
to that reference. The strongest rival is that the replacement
reference belongs to a direction without a distinct readable current
train, or that a rival train is split from the focal one. A smaller
spacing difference would then still take the reference. This test
assigns anonymous hunting-click trains to directions. Sender identity,
recipient, audibility and a predicted behavioral action are unavailable.

## Inputs and eligible opportunities

Reuse the T-2686 tables by @gulldan with Claude
from [Rychen et al., S09 WhaleSonic](../../SOURCES.md#s09-whalesonic),
ETH Zurich version 1.0, CC BY 4.0. Read the following compressed files
from `8f90e2d502a94403471a2b97830e937c86f29dc1:experiments/who-clicks/`.
Verify SHA-256 before reading the CSVs.

| File | SHA-256 |
| --- | --- |
| `voices.csv.gz` | `eee7e74a960096c22a32f81af5fb56680d6ae0109124bdc7fffd4a87972603e1` |
| `delays.csv.gz` | `c2cb408aabd400d45a7f40fc2efa1b7e4077dbd31c380b0313b0c78a3f4eddf5` |
| `decisive-A.csv.gz` | `bae3150aa0610845a11e47b47eec9b35405cebe00572d64d1bd545fce74c8ba1` |
| `decisive-B.csv.gz` | `821f690716f911d8c36df524bdbd42b320a1e7e07fb32fc963d79050dac63b33` |

The sample consists of 38 already studied evenings, 20:00–03:59 UTC,
21 November–15 December 2023 and 29 December 2023–10 January 2024
inclusive. Group both sites, all channels and minutes after midnight
under the evening date. T-2933's published later results and selected
evenings (25 November and 2, 6, 8, 15 December) were known, as were
the 2,078 of 2,473 T-2686 later matches. Related views were used by
[#2942](https://github.com/DenisSergeevitch/whales2human/pull/2942)
and [#2956](https://github.com/DenisSergeevitch/whales2human/pull/2956).
No development nights or unspent hours enter. Repeated nights could
contain the same animals. No recording or translation check is sought.

Rebuild the later queries from the
[T-2933 plan](https://github.com/Serouce/whales2human/blob/bf455c7298b564f2174e8b34fbcdd0dc0a8ca6b6/experiments/missing-candidate/plan.md).
A train is one CSV row, with header line 1. Join the delays by line and
check minute centre, site and printed bearing. Drop `share >= 0.300`
as possible echoes. A train has a clear pooled spacing if unsuffixed
`voice > 5.750` ms and unsuffixed `quality >= 2`. Missing values
remain unreadable. Use exact printed decimals and circular angle differences.

For every clear non-echo focal Q, try the same site's 60, 120 and
180 second earlier minutes of the same evening in order. The true
reference I must be the only non-echo earlier train within 2° of Q
and Q must be the only non-echo current train within 2° of I. Check
those conditions before checking I's readability. Require I and
two other references J and K clear, all three pairwise at least 5°
apart. The spacing differences I/J and K/J must each be at least
0.100 ms. Stop at the first eligible lag and use the smallest
(angle I/J, angle I/K, line J, line K) tuple. Give the scorer I/J
and K/J separately. K substitutes for I while J and Q stay fixed.
The comparator never observes Q's bearing. Use no far queries or
repeat combinations.

Report the counts of potential focal rows with clear spacing, a
mutual direction link, a clear I, enough clear rivals, separated
bearings and both offered spacing separations. For each focal row count the
deepest stage reached across the allowed lags. The same focal queries enter both methods
even when Q is the only readable current train.

## Assignment and comparator

At the close of Q's minute, use all clear non-echo rows in that
site and minute as the query set. Both lists contain two earlier
reference rows. Give the matcher only the offered reference spacings
and current pooled query spacings. Bearings, click-level delays,
later minutes and correct labels do not enter the assignment. For
each offered list, consider every partial one-to-one assignment,
including leaving both references unused. Each used edge costs the
absolute spacing difference. An unused reference costs `p`; an
unused current row costs zero. Minimize total cost at fixed
`p = 0.100 ms`. Accept Q only when **every** minimizing assignment
places it on the same reference row. An unassigned Q or any disagreement
about Q is an abstention, even when other rows have unique edges.
Use integer spacing in thousandths of a millisecond for exact
comparison, with no row-order tie breaking.

Count a correct present label only if Q receives I. Report wrong
present label J and abstention separately. Count either accepted
label as false on the withheld list. Count joint success when Q
receives I on the present list and abstains on the withheld list.
Report numerator and denominator at the focal-row level and show
paired changes from the comparator. A second analysis feeds the
same minimization only Q. This gives the independent strict-nearest
rule at `distance < p`, abstaining at a cutoff or nearest-distance
tie. Also replay T-2933's published comparator for direct reference.
That comparator counts `d(Q,I) < d(Q,J)` and `d(Q,I) <= 0.100 ms`
as correct, and `min(d(Q,K),d(Q,J)) <= 0.100 ms` as false
even if the two distances tie. No source is assumed silent because
a read or a follow-up link is missing.

## Decision, finite-sample bound and diagnostics

Require at least 50 focal queries on three evenings. At the fixed
penalty, count the prediction as supported on this panel only if
at least 75% receive I and at most 10% of withheld lists are accepted,
both pooled and when dropping any one evening. A miss with enough
coverage retires the fixed prediction. Show counts per evening and
equal-evening means. Also omit 25 November and 6 and 8 December
together. No click-level intervals or independent-whale error bars.

Compute the **retrospective bound** for each method under the same
10% budget, choosing a single nonnegative penalty for both roster
versions and all queries. For a roster, find the minimum summed
edge distance `D_k` among size-`k` matchings for each available
cardinality `k = 0, 1, 2`. Keep all focal outcomes tied at that
minimum. The minimized costs are the lower envelope of
`D_k + (2-k)*p`. Evaluate every nonnegative pairwise intersection
of the cardinality cost lines across all rosters, 0, one rational
midpoint in each open interval between successive values, and one
point beyond the last value. At a boundary consider all minimizing
cardinalities and their focal assignments. Use exact rational
arithmetic, including midpoints. List all distinct attained
(correct, false) pairs. The maximum correct count among solutions
with at most `floor(N/10)` false acceptances is the retrospective
bound. A bound below 75% rules out this family on these lists.
A higher bound is only room for a future frozen test.

Repeat the fixed scores and calculate the same bound within the
published reference guard: every pair in I/J/K has at least four
shared finite delay measurements and no three of its between-row
delay differences span 1.50 ms or less. Also require simultaneous
overlap of I/J/K for the guarded sensitivity. Match (minute, site,
direction) uniquely in the full voices table and each local
hydrophone's exported click list. A repeated key, missing key or
empty list cannot establish coverage on that channel. Use A1/A2/A3
for A and B1/B2/B3 for B. On at least two local channels, require
at least five clicks from each train strictly between the latest
first click and the earliest last click of the three. Report
uncovered triples and each guard's exclusions. A time difference
between recorders and a turn within the minute can still affect
the direction proxy.

Report sibling-set size. For the mechanism check, record whether
K has its own mutually unique non-echo direction continuation
within 2° at Q's minute and whether that row is clear, distinct
from Q and in the matcher. Use the same uniqueness rule as for I.
This diagnostic labels coverage, not biological presence. Tabulate
false acceptances rescued and introduced in each stratum. Report
individual misses and changes by focal and reference lines, including
the assignment at the fixed penalty. Treat all these diagnostics
as descriptive on spent data. A finite-sample success still needs
independently located animals and recorded source entry and exit.

Run from the worktree with the pinned files extracted in a local
input directory:
`python -I experiments/recheck-one-use-pulse-matching/score.py INPUT`
and
`python -I experiments/recheck-one-use-pulse-matching/check.py INPUT`.
Both scripts will accept the same input directory. The check will
independently enumerate candidates and matchings and confirm the
case lists, fixed counts and exact bound.
