# T03 · Does the fainter view of one call lose its last clicks?

**No verdict, and these dates could not have given one.** The plan asked for
100 calls linked across two tags. *Post hoc:* whatever the clock offset between
the two tags of a pair, the three dates hold at most 88 such calls, and 80 on
the clocks on record. The program linked 77. Where the two views of a call
differed, it was once at the end and once at the start. In 62 calls credited to
one wearer, the far view ended earlier once and the near view never did.

*(Replaced 26 December 2026: "On the three held two-tag dates only 77 calls
could be linked across two tags, short of the 100 the plan required, and one
held date linked none." That read like a near miss.)*

**Merged studies had already compared the two views of calls on these dates.**
[T-1554](missed-click-slope.md#where-it-is-weak) counted how often the two views
differ in click count: [2 of 66](../../experiments/missed-click-slope-development.txt)
on 1 April 2015 and 0 of 7 on 12 May 2016. [T-1940](cross-view-callers.md) linked
60, 9 and 1 calls with equal counts on the three dates to compare caller labels.
New here is only where the views differ, at the end or at the start.

@aklto with Claude Code · 25 December 2026, corrected 26 December after
independent review ·
[plan](../../experiments/tail-views-plan.md), committed before this program was
run on these dates · [program](../../experiments/tail_views.py) ·
[output](../../experiments/tail-views-output.md) ·
[replay](../../experiments/README.md#two-tag-views-of-one-call) · a sensitivity
check on reused Dominica dates, neither a held test nor new observations.

## The rival

[Where a call ends](endings.md) is disputed in Stage 1. One rival of any
ending rule is that a marked ending is where a fading train fell below what
the recorder or annotator could pick up. Off Dominica a loud call is often
marked on two tags of one day. The two recorders hear the same train at
different levels. If endings were detection cuts, the quieter view should
lose clicks at the end more often than at the start, and the view far from
the caller should end first.

## Method

Rows of [S01](../../SOURCES.md#s01-dominica-dialogues) on two tags of one
date are linked by their click times, never by their click count: the best
shift between two rows must align at least three clicks within 5 ms, the
shift must lie within 0.5 s of a clock offset that the sound-file pair
supports strongly (at least five row pairs, three times any other offset),
and each row must be the other's unique best match. The **near** view is the
tag whose wearer the annotators credit (`Focal = 1` in
[S19A](../../SOURCES.md#s19a-retagged-deployment)) when the other view does
not credit its own wearer. A difference counts only if one view has **more
clicks** before the first shared click (start) or after the last (end).
The development dates of W01 chose these constants. The scored dates are the
two-tag dates W01 never used to choose its rule: 2015-04-01, 2015-04-10 and
2016-05-12. The plan and the programs call them "held".

## Result

| Date | Linked calls | Same click count | End differs | Start differs | Near/far calls | Far ends first | Near ends first |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2015-04-01 | 70 | 67 | 1 | 1 | 62 | 1 | 0 |
| 2015-04-10 | 0 | – | – | – | – | – | – |
| 2016-05-12 | 7 | 7 | 0 | 0 | 0 (7 with [corrected labels](#correction-the-caller-labels)) | 0 | 0 |
| All | 77 | 74 | 1 | 1 | 62 (69) | 1 | 0 |

The sample minimum (100 calls, 40 near/far, two dates) failed on the call
count, so the plan gives **no verdict**.

The one far-view early ending is S01 rows 2719/2789: four clicks on 091a,
five on 091b, whose wearer is credited. The start difference is rows
2714/2784, where the far view has one more click at the start. The third call
with unequal counts, 2653/2744, has an extra click inside.

On the development dates, seen while choosing the constants, 377 linked calls
showed 4 end and 3 start differences, and in 150 near/far calls the far view
ended first 0 times and the near view 3 times.

A second program ([recount](../../experiments/tail_views_recount.py), *post
hoc*) gives the same held links, end and start counts, near/far counts, sign
tests and verdict. It uses the same rules and the same label join, so it checks
the code and is not an independent method. *(Replaced 26 December 2026:
"reproduces every held count". It does not recompute the bootstrap bounds, the
equal-count column, the coverage counts or the development numbers.)*

### Why the minimum was out of reach

*Post hoc, 26 December 2026* ([program](../../experiments/tail_views_posthoc.py),
[output](../../experiments/tail-views/posthoc.txt)). We tried every clock offset
between the tags of a pair and counted calls with a partner sharing three
clicks.

| Tags | Most calls at one clock | On the clock on record | Linked |
| --- | ---: | ---: | ---: |
| 091a/b | 70 | 70 | 70 |
| 100a/b | 8 | 0 | 0 |
| 133a/b | 10 | 10 | 7 |
| Sum | 88 | 80 | 77 |

For 100a/b the tag logs put the clocks 2,751 s apart, and
[T-2023](dive-order.md#camera-clocks-for-ten-tag-days) found the two logs within
5 s of each other against photographs of dives. On that clock the closest marked
calls of the two tags are 2,500 s apart. Its 8 calls are a chance level: another
offset gives 8 too. The three missing calls of 133a/b (rows 3594/3657, 3595/3658
and 3596/3659) lie in a file pair with too few calls to fix its own clock. All
have five clicks in both views, all shared, so they would add no difference.

### The pass rule is too weak

*Post hoc.* Without the minimum, the frozen rule would print **PASS** on these
77 calls. Both sign tests are far from 0.05, and the planned cluster bootstrap
gives upper bounds of 0.000 (limit 0.03) and 0.033 (limit 0.05). With one or two
discordant calls such a bootstrap is degenerate. An exact one-sided 95% bound for
1 far-first ending in 62 is 0.074, above 0.05. It is a bound on that share and
not on the planned difference between far-first and near-first, and it treats the
62 calls as independent, though they come from five excerpt pairs of one tag
pair. On the same assumption one such ending would need 93 calls to come under
0.05. *(Replaced 26 December 2026: "so these calls could not have ruled the rival
out even at full size". By the frozen rule they would have.)*

## Correction: the caller labels

*Added 26 December 2026.* The program joins S01 to S19A by recording name and
start time. That finds no label for **176 of the 679 rows**, and it counted them
as not credited to the wearer. All 52 rows of 133a are lost to a
[known clock shift](../failed/recipient-pace.md#may-12-clock-check) of
7,446.3355 s, and 121 of 173 rows of 100b to different recording names. Three
rows have no counterpart in S19A. Joined by tag, clicks and corrected time:

| Rows | First published | Corrected |
| --- | ---: | ---: |
| Wearer's calls outside the accepted file pairs | 59 | **103** |
| Wearer's calls with nothing on the other tag | 20 | **37** |
| Other calls with nothing on the other tag | 67 | **50** |
| Linked rows, wearer / other | 74 / 80 | **81 / 73** |
| Near/far calls | 62 | **69**, or 62 |

The 69 include the 7 calls of 12 May 2016. All are credited to the wearer of
133a. S19A leaves the label blank on every row of 133b, so they count only if a
blank means "not credited". Under both readings the far view ends first once and
the near view never. The links, the end and start differences and the verdict do
not depend on labels. On the development dates the repair adds no row, but two
rows of 090a (1999 and 2300) had taken the label of another call with the same
recording name and start time. With both corrected the development count is 151
near/far calls, not 150, still 0 far-first and 3 near-first.

## What this cannot exclude

- **Not independent marking.** The marks of the two views are never identical
  to a microsecond, but of the 77 calls 33 agree within 0.1 ms on every shared
  click, 16 within 0.02 ms and 7 within 0.01 ms. One team marked both tags,
  possibly looking at both. A shared convention would make the ends agree.
- **Calls not linked.** Linking needs three shared clicks. In the accepted file
  pairs 87 calls had nothing on the other tag. Each is more than 387 s from the
  nearest marked call there, so these stretches hold no pair of views to
  compare. Annotation coverage of each tag is not documented, so this is not
  evidence of silence. No marked view in these file pairs overlaps a call of the
  other tag without being linked, so none was cut below three clicks. A view
  that nobody marked stays invisible.
- **Focal is a label.** Near and far come from the caller credit, not from a
  measured level. Both views can be faint.
- **Most rows never entered.** 438 of the 679 rows lie outside the accepted file
  pairs. For 432 of them the other tag has no marked click at that time on the
  clock on record. The other six are the three calls of 133a/b above. *(Replaced
  26 December 2026: "lie in sound-file pairs whose clock offset failed the rule"
  and "The test covers only file pairs with a clear offset". A strict offset
  rule cost six rows.)*
- **One date.** 70 of the 77 calls, and all 62 near/far calls of the first
  count, come from 1 April 2015 and one tag pair.
- **Spent recordings.** All dates are Dominica Sperm Whale Project recordings
  used in many earlier studies.
  [Dates from 2015-04-01 on](../../experiments/README.md#which-recordings-count)
  are listed as already scored. They did not choose W01 or these constants, but
  they are not unseen.

## Corrections to the plan

The plan is frozen and stays as committed. Read it with these notes of
26 December 2026.

- "Before any held-date row was linked or scored" is true only of this program,
  and by our account: the plan commit is 97 seconds older than the result commit,
  and git cannot show when the program ran. The merged studies above had linked
  calls on these dates days earlier, T-1940 by the same owner. The plan names
  neither count.
- The minimum of 100 calls could not be met. The counts of T-1554 (73 calls) and
  T-1940 (70) already pointed to it.
- The plan gives rows without a label no near or far side. The program counts
  them as not credited, so the other view can become the near one. This changes
  none of the first 62 and 150 near/far calls.

## Related work

- [T-2698](ending-sound.md) tests the same rival on the sound. It searched 16
  endings for clicks nobody marked and found two, both in calls of whales without
  the tag: one 172 ms after a last mark, one inside a long gap.
- [T-297](pair-range.md) and [T-208](own-tag-reply.md) linked calls of 091a/b to
  time the two whales. T-208 found no candidates on 100a/b.
- [T-1987](../failed/ipi-vector-ties.md) compared pulse intervals of the same
  091a/b calls in the two views.
- [T-1081](listener-rule.md) found that a coda which reaches a partner tag near
  another coda is marked there in 97% of cases.

None of them asks at which end the views differ.

## Next test

The remaining Dominica two-tag days are all spent, so it takes a new collection
with two or more simultaneous recorders, each annotated on its own. Count first,
without looking at the ends, how many calls overlap in time on two recorders and
in how many encounters. Write a new plan with a bound that holds with one or two
discordant calls. The frozen pass rule should not be used again. Measure the
received level per click rather than using caller credit.

[Endings](endings.md) · [Inputs and credit](../../SOURCES.md) · [Log](../../LOG.md)
