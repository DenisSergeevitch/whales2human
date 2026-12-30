# Can one clock per recorder settle the sign of excess switching?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

**Exploratory plan before the new counts.** The same paired Dominica
dates as [#4418](https://github.com/DenisSergeevitch/whales2human/pull/4418)
will be used. There strict alternation needed unseen calls or edits.
A weaker claim, more changes than random order at the same frequencies,
could still hold. A synchronized first arrival or an independently
identified third caller could separate the explanations. I know the
237 intervals on two dates and the earlier repeat and label results.
I have derived candidate shortcuts for unnamed callers. I have not
computed bounds on excess switching or fitted these clocks.

Compare three accounts. The apparent switches could be real, could be
an effect of merging unfamiliar callers into one role, or could reflect
missing and misattributed calls. Use the count comparison of
[#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
and allow both lists in
[#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)
to miss the same event. Do not assume independent recording errors.
[@aklto's #1940](../../theories/current/cross-view-callers.md)
compares relative arrival order. Impose one shared time map on all the
calls of a date. Can this force new corrections and eliminate one
sign of the comparison?

## Scope and input agreement

This is a retrospective measurement test, not a forecast. There is
no prediction time, named speaker, identified listener or behavioral
horizon. Use every eligible date in
[S19A](../../SOURCES.md#s19a-retagged-deployment), the reannotation by
Assayag, Gero, Paradise and Diamant of Dominica Sperm Whale Project
recordings at aab40e2. All 14 dates have been used. Keep every view
on a date together, including partial records. No fitting on an
independent date or new claim about a
[response](../../theories/current/shared-rhythm.md#when-to-revisit-a-timing-question).
The results can resolve the conditional arithmetic and scope of an
alternative explanation. The archive cannot resolve unverified
attachment, timing or biological identity.

Use SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`
for S19A and `61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b`
after CRLF to LF for [paired rows](../../tools/coda-pairs.md) by
@lemonleks, [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074).
Link only. Publish no rows, names, times or sequences.

1. Parse the 3,933 rows, header numbered 1. Strip whitespace. Read
   Date as day, month, year split at slash or hyphen with מרץ and מאי
   as March and May. Within date and Tag sort by TsTo in exact decimal
   seconds and then line number. Keep all rows as barriers.
2. A usable row needs a unique start, Focal 0 or 1, nonempty REC
   and Bout, positive Duration and integer nClicks from 3 to 41.
   Every one of the first nClicks minus one ICI entries must be
   at least .015 s. Use the greater of their sum and Duration as span.
   As in #4418 exclude days 78 and 91 of 2015 with clock breaks. For
   [#4389](https://github.com/DenisSergeevitch/whales2human/pull/4389#issuecomment-8140812254)
   exclude **both** roles from 30,625 s on the unique tag with 50
   positives, 25 of them plus 34 negatives at or past that time.
3. Check all 461 S19A registry links by lines, tags and date.
   A usable link has two usable rows, part zero, blank click_twice
   and each row in just one link within that tag pair. Pick the pair
   with the most usable links on each date, breaking ties by the
   lexically first sorted tag pair, A then B. No reselection after
   applying the next steps.
4. An edge joins two linked calls with usable endpoints, consecutive
   in that order on both full recorder lists, constant REC and Bout
   on each, second start **more** than .001 s after the end of the
   first on both lists. Require equal click counts across the two
   readings of each call and absolute differences of cumulative
   elapsed times from the first click at most .005 s at every click.
   This additional opening check uses the width of the registry's
   coincidence screen. It is not proof of correct first clicks.
   Retain connected paths of one or more edges. Do not score singletons.
   A shared endpoint enters once.

## What counts as a correction

Condition on direct arrivals of one and the same first click,
the given common order as emission order and distinct wearers. A
correct positive bit means the wearer made the call. A zero excludes
that wearer only. Other sources are unrestricted, including the same
unnamed caller repeated at a distance. Assigning A, B or an outsider
costs Hamming distance to 10, 01 or 00 respectively. Do not change
row matches. A double positive always needs at least one bit change.

Assume that a wearer's click arrives no later on its own tag. This
is a separate and fallible assumption about distance, sound path,
peak selection and recording latency. Use an arbitrary real offset b
and one scale q in [1−.000020, 1+.000020] per selected pair and date
from the rate range in #3074. Let the two printed starts be x and y.
B maps to b + q y on A's scale. Allow ±.0005 s per start in its local
clock as in [#3435](../../theories/current/common-tag-clock.md).
Then A is available if x − .0005 ≤ b + q(y + .0005).
B is available if x + .0005 ≥ b + q(y − .0005).
Allow any outsider regardless of time. These are necessary tests in
a relaxed model. No full paths, travel times, depth or continuous
separation between receivers need fit. No reuse of these same matches
as independent evidence of synchrony.

First minimize the number E of bit changes summed across all scored
anchors on each date. Include **all** assignments attaining the
minimum across **all** allowed clocks. Compare E with the number
of double positives alone. An exact finite search should suffice.
With fixed rate a feasible assignment allows an interval of offsets.
Try the rate endpoints and crossings of an A lower and a B upper
bound. Prove coverage of boundary ties and unbounded offsets. Check
the shortcut against direct enumeration on small invented clocks.

## Unit, alternatives and decisions

For a path of n calls with source counts n_j and C adjacent changes
let S = C − (n − sum(n_j²)/n). This subtracts the mean under every
uniform permutation of the same multiset, including every unnamed
source separately. Sum S over paths within date, then over dates.
Use the minimum and maximum possible sum at the smallest E, counting
every possible assignment of outsiders to equal or distinct sources.
Do not compare to a fixed pooled frequency after changing sources.
At any fixed clock only double positives can give ties between A and B
at the local minimum. For anonymous stretches try balanced splits to
minimize S and alternating two outsider names to maximize S. Prove or
replace these rules and compare against all partitions on small paths.

Repeat allowing a call absent from both lists. Permit at most one
such insertion per path, in any internal gap and with any identity.
No limit on how short that unlisted call can be. No omissions outside
the endpoints and no changes in E for insertions. Recompute lengths,
counts and permutation means. Report bounds with none, at most one
in the whole collection and at most one per path. Where a sign is
fixed without omissions, find the least number of insertions under
this cap that can erase it, if possible. Reuse a single clock and a
single consistent assignment per path in each optimization. Report
finite identified extremes, not a population confidence interval.

Predict that the shared clock will cost at least one extra bit on
at least one date and that even at minimum cost **both signs** of
pooled S will remain possible without insertions. Judge separately.
Require at least two dates with ten scored edges each and 50 pooled
edges. Otherwise the archive test is inconclusive. A nonnegative
minimum or a nonpositive maximum fails the second prediction.
Report every date's contribution, all exclusions and the result
without the largest date by edge count, earliest on ties. As a
countercheck permit either wearer's assignment on any mark without
timing tests. As separate sensitivities fix q = 1, widen the error
to .002 s per start, or use all eligible edges without the additional
click alignment requirement. Refit clocks and E in each case.

A stronger follow-up would require equally defined complete chains,
independent timing and separate markers for third voices. An unstable
sign would rule out reading true switching from these lists under
the selected assumptions alone. A stable sign would still be specific
to those assumptions and the minimum-error criterion.
