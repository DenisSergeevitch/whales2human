# After a change of count, does the new count recur?

26 December 2026 - Exploratory audit, before inspecting fourth calls.

On the same seven Dominica dates as [T-896](../../theories/failed/heard-count.md)
and [T-3092](../../theories/failed/count-roles.md), a match on the first
return could just reflect a common count. If it lasts, the **next** return
should repeat the new count more often after a match to the other role
than after the same change without that match.

I have seen the published 991 gaps, 406 cues, 156 disagreements, 101
repetitions and 21 matches (17 fives), earlier methods and input headers.
[T-298](../../theories/failed/other-count.md) and
[#422](https://github.com/DenisSergeevitch/whales2human/pull/422) also
concern the first return. See the [guide](../../theories/current/coda-choice-summary.md).
This is a retrospective test of what the annotations can distinguish.
No reserved data, model fitting, new encounters or translation check.

## Inputs and clock

Use the [three pinned inputs, credits, URLs and SHA-256 values](../count-roles/plan.md#inputs-and-split)
from T-3092, checked before reading. Keep them outside version control.
DSWP recordings, Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment)
for counts and roles, Sharma et al. with Project CETI
[S01](../../SOURCES.md#s01-dominica-dialogues) to restore section names and
@lemonleks [S3092L](../../SOURCES.md#s3092l-cross-tag-links) for provisional
cross-tag exclusions. Separate table terms unclear. No data redistribution.

Use all marked sections of the following tags (prefix sw), grouped by the
date map in [T-3092](../count-roles/audit.py), including partial dates.
Keep all views, S06 and reannotations together. Individuals may recur.
The last columns give the sensitivity view and suspected release time.

| Date | Tags | View | Flag in seconds |
| --- | --- | --- | ---: |
| 2014-04-16 | 106a 106b | 106a | 30655 |
| 2014-04-24 | 114a 114b | 114b | 23390 |
| 2014-04-29 | 119a 119b | 119a | 33470 |
| 2015-03-02 | 061b | 061b | 26830 |
| 2015-03-19 | 078a 078b 078c | 078a | 35600 |
| 2015-03-26 | 085a | 085a | 34260 |
| 2015-03-31 | 090a 090b | 090b | 32485 |

Reproduce [the parent selection](../count-roles/plan.md#reconstruct-the-disagreement-table).
Header = line 1. Keep Focal 1.0 (B) or 0.0 (other, potentially pooled).
Within tag and REC, replace sw061b00 by the unique sw061b REC in S01 at
the same decimal TsTo, stopping on ambiguity. Sort by TsTo, then line.
Start = TsTo. End = start plus the sum of the first nClicks - 1 positive
ICIs in order (Python floats), using Duration instead if any is missing,
nonpositive or more than 40 needed. No cross-clock shift.

Take consecutive B calls P and Q with 0 < Q start - P end <= 30 s.
A is the other call with latest end strictly between P end and Q start,
breaking end ties by larger line. Skip if absent. Recount the parent
classes (clip counts to 3 through 8) on literal and restored sections.
Stop unless both give 991 gaps, 406 cues and 101/21/34 P/A/neither on
156 disagreements. Trace the 21 class matches through exact matching
and follow-up. Never equate two different counts above seven.

## The fourth call

For **all 406** restored cues, keep changes of literal count (Q != P).
R is the immediate next marked B call in that tag and section. Require
0 < R start - Q end <= 30 s. Report absent R, overlap and long gap
separately. Never substitute or count missing follow-up as a failure.
At R's first marked click, conditional on this recorded return, ask
whether R has Q's exact count. Exposure = A and Q have the same exact
count. Inspect **non-five Q** first because of the known dominance of
five. Report Q = 5 separately. Report counts by date and line locators
for hits and misses. The past labels are retrospective. No claim that
boundaries, sources or even A's completion are knowable online.

For each tag, restored REC and exact ordered (P,Q) count pair, compare
the R = Q rate with and without exposure. Use only cells with both,
weight each by its smaller arm size, report the weighted rate difference
(exposed minus control) and the number of dates with both arms in a cell.
As a check, hold R fixed and rotate exposure flags in Q start then line
order within each cell through every shift including zero. Report total
exposed hits, sum of cell means and sum of extrema across all cells,
including fixed cells. These are bounds on the table, not probabilities
of conversations. A call can occur in several trials.

For the strict sensitivity apply [T-3092's exclusions](../count-roles/audit.py)
to P,A,Q in its order (other view, end >= flag - 30, fallback, either
line of any S19A link, disputed B, A start <= P end). A disputed B has
a different tag's focal call that day with equal count and stored prefix
length and all corresponding gaps differing by < 0.002 s. For eligible R
exclude release, fallback, link, dispute in that order. Finally exclude
any other-role start strictly after A start and before R start, so no
further marked prompt intervenes. Never infer silence from an empty gap.
Report each loss. Recompute with each date omitted for both screens.

## What can this audit resolve?

The directional prediction requires a positive primary difference
surviving every date deletion and the strict screen. A defined nonpositive
primary contrast fails the direction here. Missing comparisons, dependence
on one date or a conflicting sensitivity leave persistence unresolved.
Even perfect retention cannot separate the explanations without both
arms at the same transition. At most four non-five matches from the 156
published disagreements could carry over before follow-up. Additional
within-class changes could come from the other 250 cues. This is a support
audit, with no power claim about absent responses. Attribution, echoes,
propagation, attachment, missing calls and shared behavior remain open.

Run `python -I experiments/retained-count/run.py DATA --cases` with
`retag.csv`, `dialogues.csv`, `pairs.csv` in DATA. Independently recount
the key cases from source lines before reporting.

## After scoring - 26 December 2026

The primary contrast was 1/1 versus 1/1. The strict screen first rejected
two non-five matches for their view and one for missing intervals. On
inspecting these three locators and the paired control, other marked
starts were visible too. To see whether the view choice is essential,
also report the two existing order checks alone, across all eligible
changes, ignoring quality and tag exclusions. Require A start > P end
and no other-role start in (A start, R start). Show the two failures
separately, allowing overlap. This post hoc diagnostic changes no primary
comparison. It uses complete annotations and cannot verify hearing.
