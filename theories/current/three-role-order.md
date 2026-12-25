# How sensitive are three-role repeats to missing calls and ordinary pacing?

**Of 2,462 single deletions, 2,428 created no new repeat.** Of the 34 that did, 24 created one, seven created two, two created three and one created four. In total 48 windows appeared and 294 disappeared across the separate deletions. The four-window case is the maximum. The longest observed run retained an original A–B–C repeat after any single insertion.

Only one of 46 measurable repeats passed the within-click pulse check. The pace comparison has little ability to detect modest effects, and 44 of 49 repeats come from the same tag on one day. The observations cannot settle whether three distinct whales coordinated.

Exploratory T02 check by @yes-i-like-pina-coladas with Codex. [Timing controls](../../experiments/three-order/coordination-plan.md) · [Omission plan](../../experiments/three-order/missing-voices-plan.md) · [Replay](../../experiments/three-order/README.md). We knew the observed counts before specifying the pace control and saw the long runs before testing omissions. This is a retrospective check of tag annotations. Nothing here verifies three identified speakers, the separate May 2008 audio candidate or coordinated behavior.

This asks about **adjacency in an incomplete record**. A role is a
local label. We do not know that the same label follows the same whale.
See [#158](https://github.com/DenisSergeevitch/whales2human/pull/158)
for an attribution counterexample, [#162](https://github.com/DenisSergeevitch/whales2human/pull/162)
for a related two-tag order check and [#131](https://github.com/DenisSergeevitch/whales2human/pull/131)
for partial annotation. [PR #14](https://github.com/DenisSergeevitch/whales2human/pull/14)
separately tests a selection problem in forecasting descent.

## Remove one marked series

For the single four-window case, consider S19A sw061b00, March 2, 2015, lines 558–567 (header is one).
The fifth start, line 562, overlaps both adjacent series by duration.
Map local roles 2, 3 and 1 to A, B and C for this example.

| Records shown | Order | Six-start repeats wholly inside |
|---|---|---:|
| All ten | A B C A **C** B C A B C | 0 |
| Hide line 562 | A B C A B C A B C | 4 |

Line 562 begins at 15,615.0804 seconds on this tag. The first new window uses lines 558, 559, 560, 561, 563 and 564.
The four windows share starts. This is a deliberate deletion from
a real annotated series, with no evidence that the actual annotator
missed this call. The same issue can arise if the recording misses
a distant or masked source.

We hid each of 2,462 annotations separately across the same seven
development views. Re-sort by start, keep all intervening marks, count
six consecutive, untied starts from one REC, ≥4 clicks each and ≤10 s
total, with distinct ABC and the same order again. Report new windows
by their original line numbers, even when a different window is lost.

| Hidden row | Deletions tested | Created ≥1 new window | New windows | Destroyed windows |
|---|---:|---:|---:|---:|
| Overlaps another series | 1,219 | 30 | 42 | 232 |
| No duration overlap | 1,243 | 4 | 6 | 62 |

Across these separate counterfactuals 34 removals created windows,
30 increased the total and 134 decreased it. The 294 destroyed
occurrences equal six times the 49 original windows. Only 061b and
078a changed. Within those views, 26/653 vs 4/617 deletions on 061b
and 4/92 vs 0/90 on 078a created a window. This compares **sensitivity**
to deletion. We cannot estimate a real omission probability, and denser
calling offers more ways both to overlap and to create a repeat.

## Put unknown starts back in

Put a barrier between adjacent marks where an unknown series might have
begun. It breaks every original window spanning that gap. No role, click
count or new window is assigned to it.

* The 14-start run on 061b (585–598) contains nine overlapping windows.
  All 13 single insertions and 75 of 78 distinct pairs of insertions
  retain a complete original six. Only cuts after lines 588 and 593,
  589 and 593, or 589 and 594 break every original repeat.
* The eight-start run on 078a (1349–1356) contains three windows.
  Three of seven single insertions already break all three.
* Across the entire inventory, it takes ≥18 affected gaps on 061b
  and ≥2 on 078a to break all 49 existing windows. The 13 windows
  whose return-time range is ≤10% of the mean can all be broken with
  six and one respectively. Changing a single role at selected starts
  instead requires 18 and two for all windows, five and one for the
  close ones. Assigning a distinct new label to each changed start
  achieves these minima for the original windows. Systematic role
  splits or merges could alter many marks at once.

These are combinatorial counts. No distribution of missing calls is
assumed. This calculation does not make coordination more likely.
Reordering intervals within each role produced comparable runs on both dates.

## Does the pattern exceed an ordinary change of pace?

Scan [S19A](../../SOURCES.md#s19a-retagged-deployment) on the seven development
views. Require six consecutive untied starts, ≥4 clicks each, same REC,
≤10 s total span. The first three labels must be distinct and recur
in order. Close timing means the three return intervals have a range
≤10% of their mean. One view per development date gives 556 eligible windows. The controls reorder each role's own successive
intervals inside REC, split at gaps over 10 s. They keep the first
and last times, label counts, gaps and arriving click counts. This
retains a great deal of synchrony at bout boundaries. Roles whose
intervals cannot be reordered supply little information.

| Date and view | Eligible | Exact | Close | Pace control, expected exact (central 95%) | Longest order, observed / control range |
|---|---:|---:|---:|---:|---:|
| 2 Mar 2015 · 061b | 395 | 44 | 11 | 33.0 (19–48) | 14 / 8–19 |
| 19 Mar 2015 · 078a | 43 | 5 | 2 | 2.3 (0–7) | 8 / 0–11 |
| Other five development dates | 118 | 0 | 0 | 0 (0–0) | 0 / 0–0 |

Over 1,999 reorderings the estimated plus-one upper tails are approximately
.086 and .145 for exact counts, .166 and .098 for close timing, and .224
and .235 for longest runs. Shuffling labels at fixed times
within REC gives only 1.59 and 0.09 expected exact repeats. That
comparison destroys each role's own timing. The pace control varies the
number eligible too. The controls are descriptive, with no adjustment
for the initial search, activity changes or dependence across windows.

### What could this comparison detect?

Following [@siriusfreak's review](https://github.com/DenisSergeevitch/whales2human/pull/490#pullrequestreview-6436984601), we pooled the seven development views **within each existing draw**. This additional check is exploratory. The windows remain dependent. Counting clusters joins windows that share any start, including chains of overlaps.

- The 49 repeats compare with a simulated mean of 35.32 (SD 7.89, approximate upper tail .058). The 17 clusters compare with 13.52 (SD 2.16, approximate upper tail .085). Fifteen clusters come from 061b.
- With a one-sided 5% cutoff, the first counts to cross the simulated threshold are 50 windows or 18 clusters. In a simple sensitivity exercise, adding a fixed integer to every simulated count takes **22 extra windows** or **six extra clusters** to reach 80% detection. The observed differences from the means were about 14 and 3.5. We cannot exclude a smaller effect.
- These are separate count-shift benchmarks under a fixed reference distribution. They are not estimates of biological power or the number of new encounters needed. Actual coordination could change variance, cluster size and eligibility. The thresholds depend on the simulation and its assumptions. See the [calculation](../../experiments/three-order/README.md#checks-after-review).

The pace control asks whether ordering is unusual **given each role's local activity periods and interval distribution**. It preserves the timing of block boundaries and thus some between-role timing. On 061b, 23 of the 123 distinct starts in repeats are fixed endpoints. Even other starts may barely move. Shifting entire activity blocks would also disrupt the timing of shared activity. The reviewer's exploratory shifts of up to 30 and 60 seconds gave different tails. We did not reproduce those alternatives or choose between them by the resulting tail.

The key `sw061b00` covers 838 of 1,270 S19A marks on 061b. Those 838 have the same shortened key in S82R when joined by coda ID. The full workbook has two additional 061b rows, one with that key. Removing the same-REC filter within each tag leaves the observed repeat windows unchanged. The key can still change which gaps the pace control can exchange.

### Are the roles distinguishable?

The **49 windows share 138 starts in 17 clusters**. Thirteen close
windows form six clusters. All 49 have overlapping calls, 21 have
a click within 2 ms of another row, seven among the 13 close ones.
No adjacent pair contains the other's complete gap list within 2 ms per
gap. Of 46 windows with sufficient within-click pulse measurements,
one passes the [stability and separation test](../../experiments/three-order/README.md)
applied to the paired roles. It is lines 327–332 with 20.1% return
spread. None of the 13 close windows passes. Off-axis reception and
overlapping marks can defeat this diagnostic.

Of the 46 measurable windows, only **17** have stable inter-pulse intervals within all three roles (two measurements per role within 0.15 ms). In **18**, at least two role medians are within 0.15 ms of one another. These counts can overlap. In 18 of all 49 windows the six marks even share the same S19A type, `1+1+3`. These are warnings about possible attribution errors. They cannot establish that two labels represent the same animal.

Across the 14-start run, the medians of available per-coda pulse estimates are 3.054, 2.517 and 2.717 ms for roles 1, 2 and 3 (5, 5 and 3 usable codas respectively). The 0.200 ms difference between roles 2 and 3 falls below the 0.30 ms separation requirement. All four marks for role 3 carry type `4R2`. Row 587 has two out-of-range values and fails the three-valid-measurement rule. A type-specific cue could influence attribution.

The longest run is **2–1–3 four times, then 2–1** (S19A 585–598,
15,655.1602–15,672.8881 s, sw061b00). Inside it, lines 592–597
return after 3.9844, 3.9891 and 3.9683 s. The closest two starts in
that window differ by 85.8 ms. A direct path difference of 128.7 m
would explain that gap for simultaneous emissions. Over all 49 windows,
49, 42 and 15 retain every internal ordering if the maximum difference
in direct path lengths is respectively 15, 75 and 300 m, holding
membership fixed. The corresponding close-window counts are 13, 13
and four. These are sensitivity bounds, not known distances.

A second version of these observations, S01, has 55/580 repeats
including the same 49 by tag, role and start, plus six others. S19A
103a has 0/5. Inventory only, including other views and previously
used dates, gives S19A 0/119 and S01 0/124. No pooling across versions.

## Look for the gaps on another view

[S01](../../SOURCES.md#s01-dominica-dialogues) and [S82R](../../SOURCES.md#s82r-recording-identifiers) each have a corresponding six with matching roles and
click counts for all 49 windows within 2 ms per start, in one REC within
each version. Neither contains a further start between the six more
than 2 ms from every known onset. These are overlapping releases and
could share the same omissions. The truncated REC key sw061b00 also
contains ties elsewhere. The check rejects local ties, whereas #162
excluded whole tied RECs. All 49 retain their local order in S01.

On March 19, 2015, using the [five alignment anchors](../../experiments/three-order/README.md), only **five
of 15** unique starts on 078a matched count and all gaps on 078c
within 2 ms per gap and 200 ms adjusted onset. Ten had no such match.
None was matched on 078b. At most three of the six starts of a given
window matched another recorder. No clearly additional interior onset
was marked on another tag beyond the 200 ms uncertainty margin. On
March 2 there is no second tag here to check the 14 starts. Absence of
an additional mark supplies little reassurance when so many original
marks also lack a second view.

**Best next check.** Independently annotate the continuous 061b segment
around 15,655–15,673 s, blind to the proposed roles. Include all faint
and overlapping series. Especially inspect the gaps after 588, 589,
593 and 594, with matched off-target intervals. Use a second receiver
and localize the sources where possible. Publish disagreements before
using the order to fit a timing or recipient model.

On fresh synchronized tags, identify three callers without using their timing. Fix their individual pace estimates before each new start. Test whether repeating the order improves a forecast of the next identified caller beyond those pace estimates. Keep missing and ambiguous starts in the denominator. Without a gain across encounters and stable counts across independent annotations, withhold a coordination claim.
