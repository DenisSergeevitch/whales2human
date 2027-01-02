# Could choosing the mergers reproduce the repeated endings in W04?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

## The question

[W04](../../discoveries/fourth-click.md) relates a sharp speed-up by
the fourth click to reaching seven. @makifag in
[#1289](../../discoveries/fourth-click-tails.md) finds unusually
similar endings among the sharp sevens compared with random mergers.
The [original plan](../w04-tail-repeat-plan.md) and later qualification
leave deliberate selection open. How much could an observer choosing
**the most repeatable** mergers achieve? Separately, can two previously
observed rhythms supply all seven clicks if the offset is unrestricted?

I have seen the published scores, examples, the comparison of 30
calls to samples from 66 mergers, and the original program. I know
the records from earlier studies. No optimisation or partition of
these targets has been run. This is exploratory. The two questions
have different reference classes. Neither tests caller identity,
hearing or behaviour. No missing response is at issue.

[Earlier boundary checks](https://github.com/DenisSergeevitch/whales2human/pull/494)
by @zom-2018 shift or rejoin whole rows.
[#1178](https://github.com/DenisSergeevitch/whales2human/pull/1178)
by @aklto leaves most audio examples there unresolved.
[#1319](https://github.com/DenisSergeevitch/whales2human/pull/1319)
by @makifag reports late rhythm on further dates.
[Our earlier test](https://github.com/DenisSergeevitch/whales2human/pull/1101)
joins two rhythm templates at one shared click. Here the two proposed
sources own disjoint clicks and their clicks can interleave.

## Units, data and versions

Read comma-separated UTF-8 with optional BOM. Strip field values.
The header is line one. Verify each SHA-256 before use.

| Input | SHA-256 |
| --- | --- |
| [S01](../../SOURCES.md#s01-dominica-dialogues) sperm-whale-dialogues.csv, Sharma et al. | `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2` |
| [S19A](../../SOURCES.md#s19a-retagged-deployment) retagged table, Assayag et al. | `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` |
| [#3074](../../tools/coda-pairs.md) project pair list by @lemonleks | `61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b` |

Restrict each table separately to W04 development dates, using
characters 3–5 of REC (one-based) as day numbers. In 2014 use
106, 114, 119. In 2015 use 061, 078, 085, 090. Group by that number.
Treat 090 as one recording date unit including any continuation into
the next day. Map the first six characters to a recorder within a
date. Use the complete REC value as the local comparison group.
Never infer order across recorders. S19A is another reading of the
same events. There is no independent replication.

Read TsTo and ICI1 through ICI(nClicks−1) in seconds. Use integer
tenths of a microsecond with ties to even. Leave out calls with fewer
than two clicks, missing times or nonpositive required gaps. For the
published S01 comparison also check the source program's rounding
of gaps to four decimal places in milliseconds and its floating-point
time comparisons, reporting any difference affecting membership.
Treat Whale as a local annotation only. Two distinct nonempty role
strings on the same REC define a candidate pair. Neither supplies a
verified source. No type or enduring identifier enters.

As in #1289 require gaps 1 and 2 at least 220 ms and gap 3 in
[15,160) ms. Sharp means six times gap 3 is strictly below the sum
of gaps 1 and 2. Mild means eligible but not sharp. A seven has at
least seven recorded clicks. The observed targets are sharp sevens.
A tail is gaps 4 through 6. Keep the table as written without audio
repairs. In the published reconstruction consider rows of four or
more clicks in file order. Omit a row if an earlier retained one on
the same date from a different recorder has the same number of
clicks and every gap differs by strictly less than 2 ms.

Check for 30 sharp hits among 63 and 18 mild hits among 368, and
66 merged candidates below. Resolve arithmetic or screen mismatches
before drawing conclusions. Distinguish the published selection
from a second version in each table that drops the rows designated
by #3074. For each matching pair in dialogues or S19A omit
click_twice if set, otherwise the larger line. Use this alternative
in place of the older cross-recorder filter on observed targets.
For material used to construct mergers keep each recorder's full
local view. Group lines linked by any path in that table's pair list
as a single resource for no-reuse constraints.

## A. A finite pool with measured offsets

Rebuild the #1289 pool. Exclude every eligible seven, sharp or mild,
from **both** parts. Use every pair of remaining calls in one REC,
sorted by TsTo then line, with different roles and second start
strictly less than 300 ms after the end of the first call. Derive
ends from gaps and keep overlaps too. Combine both sets of marks on
the same clock, without coalescing any clicks. Keep sharp sevens
with all first six gaps at least 15 ms. Iterate REC groups in order
of first eligible material in the file, pairs by first then second
position. In this order retain a merger unless a retained merger on
the same date already agrees within strictly less than 2 ms at
every gap both contain, up to the shorter length. Preserve all
original candidates for an additional check of that filter.

The distance ratio between two tails is the largest larger/smaller
ratio among the three corresponding intervals. A row's score is
the log of the smallest ratio to a comparable other row. Use the
median S of these scores. An isolated row counts as infinity. For
the observed rows, two are comparable if on different dates or on
one recorder at least 300 s apart in start time. Verify S=.085 to
three places and .097 after dropping day 061 with known missing
marks. Compare products of the two central ratios for even sample
sizes, or the squared middle ratio for odd sizes, by exact arithmetic.

**Primary conjecture.** Even an unrestricted choice without
replacement of the observed number of mergers in this finite
catalogue cannot reach the observed S. Test it first with every
pair comparable, granting more freedom than the original random
layout. Prove the optimal value and give a constructive subset.
The proposed route is to sort each candidate's nearest ratio in
the entire pool. Verify on exhaustive small examples. Compare full
S01 with its original pool and repeat the reduced target on the
full pool used in #1289. Also remove 061 from both sides.

**Stronger restrictions.** Give the picker the original date,
recorder and first start of each merger. Use the observed
comparability rule on these starts and require that the selected
mergers share no source row or #3074 component. First choose any
dates. Then require the same number of selected mergers per date
as observed sharp targets. Try to meet S, retaining the target count.
Repeat on the full pre-filter candidate list, and for each table
under the #3074 target definition, full and with 061 removed from
both sides. Where the candidate count is too small, mark insufficient
supply. Use the graph of ratios at or below each proposed central
threshold. A vertex counts if selected along with a selected
neighbour in the graph. For even size 2r require at least r at the
lower threshold and r+1 at the upper, whose product cannot exceed
the observed central product. For odd size require r+1 at the middle
threshold. An exact witness must satisfy all original comparisons.
For exclusions use exact lower bounds or a second exhaustive
feasibility check. Mark solver-only negatives unresolved. Do not
equate failure in a more restricted class with failure in a larger one.

A constructive match defeats the corresponding **worst-case**
exclusion only. It does not imply random or deliberate mergers are
likely. If the primary lower bound exceeds S, that conclusion covers
that finite pool, not unseen donors or repeated draws with replacement.

## B. Two shorter rhythms with unrestricted offset

For each sharp seven ask if its first seven clicks can be partitioned
between two shorter rhythms. Try all undirected partitions with both
parts of size at least two by putting click one in the first part.
Within each part, subtract successive assigned click times. Fit these
gaps to the opening gaps of a donor with at least that many clicks.
Use all positive-gap material defined above, excluding eligible
sevens and excluding the target date. Truncate each donor after its
assigned number of marks. No shift, global scaling or relative phase
restriction applies to the two first marks. Require distinct donor
records and distinct #3074 components within a fit. Donors may recur
between targets. This makes coverage an upper bound on a fit with
limited stock. Require every assigned gap within multiplicative
factor 1.05 inclusive, the tight support criterion of #1289. Report
also 1.02, 1.10, 1.15 and 1.20 as sensitivities. Keep even very short
observed gaps in the target. They may separate two voices.

The conjecture is that fewer than half of the observed sharp sevens
admit such a fit at 1.05. Show each date's numerator and denominator,
the range after dropping one target date with fits fixed and the
result after excluding 061 as both target and donor. Also use a
strict version requiring exactly seven observed marks and exact
donor lengths. Separately allow a single unmodelled mark and fit the
remaining six to one donor prefix, showing a possible failure of
the two-mark assumption. These alternatives cannot change the
primary decision.

Controls use the same seven-mark partition on the retained known
mergers. Report the fit rate with the donor date withheld. With all
dates allowed the algorithm must fit at factor 1 every known merger
whose generating parts each appear at least twice in the seven
marks and belong to distinct resources. Compare observed sharp
and mild sevens to a **single** seven-mark prefix from any other
date, including eligible sevens. Also report two-part coverage
for the mild sevens. Report #3074 versions for both tables using
the same full material pools. Any selective comparison must
respect these different denominators.

If the dictionary misses half or more of known mergers at 1.05
with dates withheld, treat low two-part coverage as inconclusive
about unseen examples. This test is about the support of observed
short rhythms. Unrecorded rhythms, later truncation, voice-specific
changes, annotation errors, common echoes, missing clicks and the
incidental match rate of a large dictionary all remain possible.
No claim of a true source count follows. Reproduce the central
findings with separate parsing and distance calculations and
publish only aggregate evidence and original code.
