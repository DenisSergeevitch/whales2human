# T03 · Which call actually comes next?

**Find the next annotation before removing views of the same exchange.**
In a reconstruction of [issue #173](https://github.com/DenisSergeevitch/whales2human/issues/173),
30 of 2,473 consecutive pairs skip at least one original same-label
annotation. For example, on `sw090b004_27614`, label 2, the call on
CSV line **2496** ends **2.9861 s** before line **2498** starts.
Removing lines 2498, 2499, 2500 and 2502 as possible second views
links 2496 directly to **2504**. That gives **20.9816 s**. All four
intervening annotations still matter for timing on this recorder.

The median interval ratio after a successful [W01 ending forecast](../discoveries/closing.md)
is **0.8732** on one intact tag per Dominica date, **0.9407** giving
each contributing date equal weight and **0.9647** without the busiest day.
The estimated size depends on how we weight calls, groups and dates.
The birth encounter gives a ratio close to one. Neither result can
establish acoustic silence or identify a listener.

**In the birth encounter, three changed links move the matched score
across the 80% threshold in [#107](https://github.com/DenisSergeevitch/whales2human/pull/107).**
The same clicks and the same number of short gaps in every segment
give either 80.45% or 77.09% of the original advantage. Keeping the
gap category at each particular start fixes it at 80.45%. The [worked
example](#three-links-change-the-score) identifies the extra assumption.
Two [published rules for reusing tracks](#two-rules-that-never-see-the-score)
give **68.16% and 64.80%**. Neither reaches 80% after omitting any
one of the 17 segments. All are readings of a single encounter.

@aumkara · 2026-12-20, updated 2026-12-22 · exploratory
· [plan and amendments](ending-interval-audit-plan.md)
· [intervals](ending_interval_audit.py) · [track assignments](ending_layers.py)
· [open question](../theories/current/endings.md).
The initial calculation (`de39d85`) used the two CSVs and issue totals.
We located the package through @RenatBogdanov's
[#222](https://github.com/DenisSergeevitch/whales2human/pull/222)
after that reconstruction. We read the source and recomputed the
quantities independently. No code from a contributor fork was run.

## What goes into a ratio

A coda is a series of clicks. In an eligible fast opening W01 looks for
the first gap of at least 100 ms ending at click nine or later.
A **hit** means that at most two
more clicks follow in the annotation. We know this at the annotated
end. All remaining rows, including misses and abstentions, form the
comparison. This is a retrospective description of follow-up.

Within the same recording and local label, subtract the last click
time from the next annotated start. Exclude negative intervals and
leave final rows unscored. Divide each hit interval by the median
comparison interval in its group, requiring a positive median. A ratio
of one is the local baseline. The result below is the median of those
ratios. Groups are recording × label; dates include all groups recorded
on the same day. No resampling of individual calls or significance test.

| Selection | Rows | Eligible | Issued | Hits | Hit with successor | Ratios / groups | Pooled | Equal groups | Equal dates |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| S01 most rows per day, primary | 2,491 | 104 | 65 | 62 | 57 | 56 / 17 | 0.8732 | 0.9647 | 0.9407 |
| S01 first tag alphabetically | 2,442 | 104 | 65 | 62 | 57 | 56 / 17 | 0.8732 | 0.9647 | 0.9407 |
| S01 all views, inventory only | 3,030 | 124 | 75 | 72 | 66 | 64 / 21 | 0.8732 | 0.9647 | 0.9407 |
| S01 reconstructed #173 | 2,748 | 115 | 74 | 71 | 65 | 62 / 19 | 0.8623 | 0.9647 | 0.9407 |
| Same rows, original adjacencies only | 2,748 | 115 | 74 | 71 | 64 | 61 / 19 | 0.8528 | 0.9272 | 0.9407 |
| S05 all 17 segments together | 5,731 | 96 | 84 | 79 | 77 | 77 / 16 | 1.0189 | 1.2295 | 1.0189 |

Equal groups and equal dates take a median of the respective medians.
The rows reuse observations. The launch W01 benchmark, which handles
cross-tag duplicates for long calls only, reproduces 71/74 and 79/84.
The primary comparison keeps intact windows on one tag per date.

| Development date | S01 rows per tag | Primary ratios | Median | Pooled omitting date |
| --- | --- | ---: | ---: | ---: |
| 2014-04-16 | 106a 107, b 68 | 7 | 0.9407 | 0.8528 |
| 2014-04-24 | 114a 1, b 50 | 0 | — | 0.8732 |
| 2014-04-29 | 119a 95, b 94 | 0 | — | 0.8732 |
| 2015-03-02 | 061b 1,284 | 35 | 0.8503 | 0.9647 |
| 2015-03-19 | 078a 185, b 20, c 59 | 4 | 1.0270 | 0.8623 |
| 2015-03-26 | 085a 436 | 7 | 1.1906 | 0.8718 |
| 2015-03-31 | 090a 334, b 297 | 3 | 0.7185 | 0.8745 |

Two of five contributing dates go the other way. The sign survives the
planned checks, but one day supplies **35/56** ratios. Omitting it moves
the pooled estimate from 0.8732 to 0.9647. On the reconstructed sample
it supplies 35/62. These sensitivity ranges describe this collection;
they cannot support the per-hit confidence interval quoted in #173.
S05 has one date, 2023-07-08.

## Where 2,748 comes from

The first inventory disagreed with both totals quoted in the issue.
Before comparing gap patterns we specified a diagnostic in `b63954a`.
Keep the earlier surviving CSV row of equal length when every gap
differs by less than 2 ms. Apply this across different tags on a date,
then across different windows of each tag. The second step has no time
test. The plan keeps all such rows in the primary analysis.

| Shape check | Start | Cross-tag drops | Remaining | Cross-window drops | Remaining |
| --- | ---: | ---: | ---: | ---: | ---: |
| Require an actual gap | 3,030 | 270 | 2,760 | 9 | 2,751 |
| Let two empty gap lists match | 3,030 | 271 | 2,759 | 11 | 2,748 |

The latter reproduces the reported total. The nine pairs with a
measurable gap involve nine distinct later rows. Two of the 11 pairs are
single clicks with **no gap to compare** (lines 187/866 and 1667/1908).
Across all 11, the time from the end of one to the start of the other
is **254.049 to 21,642.696 s** on the same tag clock. Even the nearest
pair (416/484) starts 254.784 s apart. Restore these rows. The
reconstructed median remains **0.862314** with all 11 restored.

After seeing that result we checked direct adjacency (`5111753`).
The first stage alone creates 19 new adjacencies. Together the stages
create 30, including the example above, the single one touching a hit.
No new hit→hit pair is created. Keeping only original neighbors removes
the artificially long interval and reduces the number of ratios by one.

**The plan gives 2,381 as a seven-date total.** The 3,030 raw rows
exceed it by 649, the 2,759 after the first filter by 378 and the
2,748 after both filters by 367. It cannot be the
count from keeping any one whole tag per development date: to get there
from the largest tags requires a reduction of 110. Switching 078a alone
costs at least 126. The other possible reductions are 39, 49, 1 and 37;
they sum to 126, and no subset can remove the excess 16. The
[package plan](https://github.com/RenatBogdanov/whales2human/blob/efa3555591b0c16990b5350df32baf97b69776f7/experiments/ending_silence-plan.md)
lists 2,381. Its derivation is missing. The replay checks all three
observed selection counts.

### How many of those calls have follow-up?

The [revised S01 audit in #222](https://github.com/RenatBogdanov/whales2human/blob/7ac748eb056915652ecf912ac53ecd0011c5c475/experiments/ending_silence_audit_s01.md)
applies both eligibility conditions in the plan. Our reverse scan
reproduces it. Find the next row of the same label **before** requiring
three clicks on the current row. Six eligible predecessors on the
restored selection have a successor with fewer than three clicks.

| Selection | Total | ≥3 clicks | Of these, no next row | With next row | Positive interval |
| --- | ---: | ---: | ---: | ---: | ---: |
| S01 restore 11 | 2,759 | 2,747 | 273 | 2,474 | 2,473 |
| S01 both filters | 2,748 | 2,738 | 273 | 2,465 | 2,464 |
| S05 | 5,731 | 5,730 | 102 | 5,628 | 5,628 |

An alternative reading, treating the estimate as an eligibility count,
would give differences of **93** with the 11 restored and **84**
after their removal. Requiring a positive interval subtracts one
in each case (3514→3516, −2.3750763 s using the sum of annotated gaps).
The plan's verification paragraph calls the figures *totals* and its
S05 number is exactly the raw 5,731, 103 above the eligible count.
The [updated #222 audit](https://github.com/DenisSergeevitch/whales2human/pull/222#issuecomment-7940894939)
also distinguishes the two units. Neither reading reproduces 2,381.
No filter or score has been changed.

After this recount, [@abarsegov pointed out a numerical match](https://github.com/DenisSergeevitch/whales2human/issues/173#issuecomment-7892970775).
We checked this example **post hoc**. On 2014-04-29 all 93 eligible
predecessors are outside the W01 opening, 92 with positive intervals.
Omitting that date gives 2,474 − 93 = **2,381**, but requires **six**
dates and restoring the 11 rows. With both filters it gives 2,372.
The original 2,397 positive controls alone exceed 2,381. Keep all seven
dates. Both April tags were included in the original analysis,
as [@abarsegov confirmed](https://github.com/DenisSergeevitch/whales2human/issues/173#issuecomment-7894043154).
That check also found a different seven-date subset with exactly
2,381 raw rows. Matching the number does not identify a selection.

**Update, 2026-12-21.** [@RenatBogdanov confirmed](https://github.com/DenisSergeevitch/whales2human/issues/173#issuecomment-7894328679)
that 2,381 was a preliminary estimate. No worksheet or row list
was saved. The original arithmetic remains unknown. Use **2,474
eligible predecessors and 2,473 positive intervals** on all seven
dates with the 11 restored for the like-for-like audit. The 2,473
transitions below refer to a different set, before requiring
three clicks and after both deletions.

### What the original checks cover

The [source](https://github.com/RenatBogdanov/whales2human/blob/efa3555591b0c16990b5350df32baf97b69776f7/experiments/ending_silence.py)
uses both shape filters and lets empty vectors match. The
[verifier](https://github.com/RenatBogdanov/whales2human/blob/efa3555591b0c16990b5350df32baf97b69776f7/experiments/verify_t03.py)
has **eight expected fields per source, 16 in total**. The two
additional distributions it prints per source have no expected values.
For this check alone, use the package's positive intervals following
nontrigger rows with at least three clicks as controls. We recover
all 16 fields within its tolerances:

| Rows | Scored hits | Above baseline | Median ratio | Median lag (s) | <300 ms | <600 ms | Next hit | Hit transitions |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| S01 2,748 | 62 | 19 | 0.862314 | 2.7759176 | 0 | 3 | 40 | 65 |
| S01 restore 11 | 62 | 19 | 0.862314 | 2.7759176 | 0 | 3 | 40 | 65 |
| S05 | 77 | 40 | 1.018863 | 1.5587400 | 8 | 15 | 11 | 77 |

**Every checked S01 value also passes with the disputed filter
removed.** These checks cannot validate that deletion. The package
verifier also admits nonpositive control intervals. The single negative
case here belongs to a group with no hit to score.

## How often was a control within two clicks?

**9 of 62 on S01 and 45 of 77 on S05.** The other comparisons
use a more distant length. In S01 line 3219 has 25 clicks; the
closest controls (3202 and 3204) have nine. In S05 line 2795 has
27 clicks and the nearest controls (2933 and 2935) have 17.

This is an exploratory follow-up to [#222](https://github.com/DenisSergeevitch/whales2human/pull/222)
at `4d1c0e8b`, planned at `c59af37e` after reading both results.
The [P3 paragraph](https://github.com/DenisSergeevitch/whales2human/blob/e3759c7a9e43f7a378cf29425aca0d850cd96017/experiments/ending_silence-plan.md#L76-L81)
mentions nine clicks and nearest length. Both the package and #222
start from controls with at least three. The [objection about the threshold](https://github.com/DenisSergeevitch/whales2human/pull/222#issuecomment-7926996746)
was withdrawn. We keep the original score and measure its coverage.

Keep positive lags of ordinary rows and W01 abstentions in the same
recording and local label. Compare each hit lag to the median of
all qualifying controls within two clicks. With fallback, use all
ties at the nearest length if the band is empty. S01 keeps 2,759 rows
after the cross-tag filter alone. Of 71 hits, 65 have a positive lag;
466, 1510 and 2461 lack a baseline. On S05, 77 of 79 hits have
a positive lag and all 77 have a baseline.

| Source | Minimum and fallback | Scored | Fallback | Distinct controls | Used more than once | Above 1 | Median | Original on same hits |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| S01 | 3, yes (#222) | 62 | 53 | 72 | 39 | 24 | 0.870699 | 0.870699 |
| S01 | 3, no | 9 | 0 | 14 | 2 | 3 | 0.911479 | 0.911479 |
| S01 | 9, yes | 31 | 24 | 18 | 11 | 12 | 0.790779 | 0.790779 |
| S01 | 9, no | 7 | 0 | 9 | 2 | 3 | 0.911479 | 0.911479 |
| S01 | W01 abstention, no | 2 | 0 | 4 | 0 | 2 | 2.428444 | 2.747743 |
| S05 | 3, yes (#222) | 77 | 32 | 37 | 26 | 47 | 1.913570 | 1.913570 |
| S05 | 3, no | 45 | 0 | 31 | 18 | 29 | 1.913570 | 1.913570 |
| S05 | 9, yes | 77 | 32 | 37 | 26 | 47 | 1.913570 | 1.913570 |
| S05 | 9, no | 45 | 0 | 31 | 18 | 29 | 1.913570 | 1.913570 |
| S05 | W01 abstention, no | 2 | 0 | 1 | 1 | 0 | 0.558967 | 1.209747 |

Raising the minimum to nine with fallback loses half the S01 hits
and changes **none** of the 31 retained ratios. On S05 the median
stays at 1.914 even after removing fallback. Controls 4173, 4244
and 4841 each enter 16 comparisons. Requiring that the control
passed the W01 opening gate leaves just hits 2048 and 2070 against
one abstention (1919) in CETI23-283. Two rows cannot establish the
direction of an effect.

### Can each hit have its own control?

Require at least nine clicks and a difference of at most two.
Match as many hits as possible, using each control once. Among
these largest assignments, minimize and maximize how often the hit
lag is strictly longer than its paired control lag. The comparison
now uses one control per hit, so it answers a different question
from the median-of-controls calculation above.

| Selection | Original ratios | Within band | Distinct pairs possible | Longer hit lags |
| --- | ---: | ---: | ---: | ---: |
| S01 cross-tag | 62 | 7 | 5 | 1–3 |
| S01 after both deletions | 62 | 7 | 5 | 1–3 |
| S01 largest tag per date | 56 | 7 | 5 | 1–3 |
| S05 | 77 | 45 | 22 | 4–19 |
| S05 without CETI23-292 | 49 | 24 | 16 | 4–13 |

The majority-coverage prediction **failed on both sources**.
The direction predictions are **inconclusive**. Assignments of the
same size give different majorities. For instance, S01 hit 2295 has
a lag of 4.1210855 s, longer than 2294's 3.9906280 s but shorter
than 2296's 4.2275667 s. These three consecutive intervals also
illustrate why distinct predecessors do not ensure independence.

- S01 supplies one pair on 2015-03-02, three on 2015-03-26 and one
  on 2015-03-31. The four remaining dates supply none. Five hits on
  2015-03-26 share just three controls (1671, 1672 and 1685).
  Omitting that date leaves two supported hits, median 2.748;
  across all date omissions the strict median ranges from 0.771
  to 2.748 with only two to five distinct pairs possible.
- In S05, CETI23-292 supplies 21 of 45 hits with controls in the band
  but at most six distinct pairs. Across the 17 segment omissions
  the strict median ranges from 1.170 to 1.975. The maximum number
  of distinct pairs ranges from 16 to 22. In every omission both
  sides of the majority decision are possible. All segments belong
  to one encounter, and the labels track overlap layers.

The ranges describe choice of controls, without assigning probabilities
to the alternatives. The high S05 median survives the length restriction.
Evidence that the ending itself matters would require more openings
of comparable length without a trigger and independent follow-up.

### Keeping every selected row

The ranges above allow different hits to be selected. A [follow-up
plan](ending-interval-audit-plan.md) at `33f294a6` asked whether
one swap could change the majority **without** changing the selected
rows. It can in both sources. These are deliberately selected examples
in maximum assignments. Times below are lags in seconds.

| Source | Hit lines and lags | Control lines and lags, in initial order | Longer, initial → swapped |
| --- | --- | --- | --- |
| S01, 2015-03-26 | 1688: 2.4162682, 1690: 6.6381779 | 1685: 5.5754273, 1671: 8.9902969 | 2/5 → 3/5 |
| S05, CETI23-292 | 4194: 0.97370, 4373: 3.36261 | 4783: 2.28900, 4173: 0.39300 | 11/22 → 12/22 |

On S01 all four calls have **20 clicks**. Initially neither hit has
a longer lag. Give 1690 the shorter control and it does. Keep
1075:1061, 1703:1672 and 2295:2294 fixed. The same example works
with the disputed deletions and with one intact tag per date.

On S05 both hits have 17 clicks; the controls have 16 and 19.
The same two length differences remain. Swapping the controls
changes one longer interval to two and takes a tie to a majority.
This sensitivity concerns one-to-one pairing only. The original
median over all available controls for each hit requires no such
choice.

## Disjoint transitions and short intervals

Among the 2,748 reconstructed rows, 275 recording-label groups leave
**2,473** transitions. They split into **40/65** hits after hits and
**26/2,408** after other calls. The overall 66/2,473 includes both;
2,747 would connect across groups. On the primary sample the same
counts are **37/57** and **23/2,225**. The longest hit run has eight
calls. On S05 the counts are **11/77** and **66/5,551**, with a
longest run of four. This is descriptive clustering. Adjacent transitions
share calls.

| Lag sample | Under 300 ms after hit / other | Under 600 ms after hit / other |
| --- | --- | --- |
| S01 primary | 0/57 · 0/2,225 | 3/57 · 8/2,225 |
| S01 reconstructed | 0/65 · 0/2,407 | 3/65 · 8/2,407 |
| S05 | 8/77 · 516/5,551 | 15/77 · 940/5,551 |

One S01 overlap (3514→3516) counts as a transition but has negative
lag. In the reconstruction, three of the 65 hit intervals have no
local baseline (starting lines 466, 1510 and 2461). Restricting to
the 62 with a baseline gives 0/62 and 3/62, as in #173. A **post hoc**
accounting check excludes W01 misses and calls with fewer than three
clicks from the controls. This gives exactly the other printed short
counts: S01 2,407 − 2 − 8 = 2,397, with 0 and 8 short intervals;
S05 5,551 − 5 − 0 = 5,546, with 516 and 939. The source inspection
above confirms the filter. With the 11 restored we get **26/2,419**
transitions to hits after other calls and 2,406 eligible control lags,
matching [#222's S01 report](https://github.com/RenatBogdanov/whales2human/blob/7ac748eb056915652ecf912ac53ecd0011c5c475/experiments/ending_silence_audit_s01.md).
Its [S05 report](https://github.com/RenatBogdanov/whales2human/blob/7ac748eb056915652ecf912ac53ecd0011c5c475/experiments/ending_silence_audit_s05.md)
also reproduces 15/77 versus 939/5,546 with the narrower controls.
Nineteen links still skip a successor after the first filter alone.

**Audio-review candidates, S01 CSV lines counting the header as 1:**
400→401 (325.6 ms) and 401→402 (392.5 ms) share a middle call on
`sw061b002_14375`, label 1. Line 1362→1363 (502.8 ms) is on
`sw078a001_3209`, label 2. That is two stretches on two dates.
Blindly recounting the audio around these boundaries could test whether
the next clicks continue the previous train. The table alone cannot.

## What survives a change of tracks?

[#149's correction](https://github.com/pafs/whales2human/blob/311d4d018e8d37ad8c5cc460fd328d80f63e5959/theories/current/endings.md)
withdraws the caller interpretation of 0/3,429 versus 524/5,628 under
300 ms. Its S05 sensitivity at the annotated end still gives 79/84
versus 71/84 after joining. Following
[#159](https://github.com/DenisSergeevitch/whales2human/pull/159),
we reproduce all 5,731 S05 labels. Visit rows in start then file
order. Use one more than the highest layer still active, or 1 if
none. Touching endpoints count as active; round each gap to 1 ns.
This yields 103 segment-layer groups with 5,628 links. A layer can
be reconstructed without knowing which whale made a sound.

[#226's plan](https://github.com/vezmenov/whales2human/blob/a53b16ad2555fd3b80fc5a23e932804137d0909c/experiments/birth-layer-plan.md)
compares specific rules for assigning layers. Here we find the full
range over **all** assignments satisfying stated constraints. Within
each of the 17 segments, hold the sets of initial and final rows
fixed. Each other start gets one predecessor and each nonfinal row
one successor. Require a strictly positive gap. Paths cannot cycle.
No call, click, opening decision or opportunity for follow-up moves.
Lengths of tracks and the pairing of first with last can change.

1. **Segment totals.** Keep exactly the supplied number of intervals
   below each cutoff, one cutoff at a time. We minimize and maximize
   the number following the 77 hits with a successor. Another 5,551
   non-hit rows have successors; the two groups are disjoint.
2. **Per start.** Also keep the incoming interval of each particular
   start in its supplied category: under 300 ms, 300 to under 600 ms,
   or 600 ms and up. This fixes both totals simultaneously.

| Cutoff | Short links | After hits as supplied | Possible with segment totals | Hit rate minus other rate, percentage points | Possible with category per start |
| --- | ---: | ---: | ---: | ---: | ---: |
| 300 ms | 524 | 8 | 1–14 | −8.12 to +8.99 | 8–9 |
| 600 ms | 955 | 15 | 1–22 | −15.89 to +11.76 | 15–15 |

The sign can reverse at either cutoff with fixed totals, even after
omitting any one segment. With categories fixed per start the full
sample stays positive. The supplied differences are +1.09 and +2.55
points. Across segment omissions these span −0.20 to +3.66 and +0.28
to +6.66 points. Only omitting `CETI23-287` changes the first sign.

There is exactly one swap of a hit's and a non-hit's successors that
changes the short count while preserving each start's category.
In `CETI23-279`, 1242 and 1243 end together. The former links to
1244 (90.6 ms), the latter to 1245 (574.6 ms). Swap their successors:
the gaps before 1244 and 1245 stay identical, but the hit on 1243
now gets the shorter one. [#183](https://github.com/DenisSergeevitch/whales2human/pull/183)
also flags shared marks involving 1243. This example does not require
two distinct whales.

## Three links change the score

[#167's replay](https://github.com/zom-2018/whales2human/blob/64c6a04c0dcd1dda92169b8740ede5759dd11f24/experiments/moved-boundary-results.md)
joins calls recursively when the gap is under 600 ms. We reproduce
the S05 calculation. Of 96 eligible rows, 12 have no trigger. Keep
the 84 forecasts and the original comparisons for the 76 with peers.
The score is matched hits minus the sum of each forecast's fraction
of successful peers. Divide by the unjoined score, 179/6. The 211
peer uses involve only 39 distinct rows.

| Reading | Hits / 84 | Matched hits / 76 | Expected | Excess in sixths | Retained |
| --- | ---: | ---: | ---: | ---: | ---: |
| Unjoined W01 | 79 | 72 | 42.1667 | 179 | 100% |
| Supplied links | 64 | 57 | 33 | 144 | 80.45% |
| Three links below | 63 | 56 | 33 | 138 | 77.09% |
| Segment totals, minimum | 59 | 52 | 39.8333 | 73 | 40.78% |
| Segment totals, maximum | 76 | 69 | 34 | 210 | 117.32% |
| Per start, either extreme | 64 | 57 | 33 | 144 | 80.45% |

No exchange of two successors preserving the segment's 600 ms count
lowers the result below 80%. Three changed links suffice. This example
in `CETI23-292` was found after the two-link search. It preserves the
number of links in **each** category, while moving the short one to
a different start.

| Start line | Supplied predecessor | Gap (ms) | Alternative predecessor | Gap (ms) |
| ---: | ---: | ---: | ---: | ---: |
| 4232 | 4230 | 1,250.7 | 4231 | 346.9 |
| 4234 | 4233 | 578.8 | 4230 | 4,380.9 |
| 4236 | 4231 | 6,064.4 | 4233 | 3,166.1 |

Line 4231 has one click left at the forecast. Adding the five on
4232 turns it into a miss. Its peers (2284, 4793 and 1507) stay
unchanged. This crosses the 80% criterion and stays above half.
The full range with fixed 600 ms totals crosses both thresholds.
Only the S05 score component was tested here. **Keep #167's no
verdict:** its planted cuts caused abstentions. Alternative links
give sensitivity bounds, with no probabilities or new validation.

### A short stretch to check first

**CETI23-287, lines 2742 → 2743, 13.42173 to 13.52831 s.** This is
the only eligible next start within 600 ms of 2742. Line 2742 is
itself a matched hit. It also succeeds as a peer 20 times: 17 times
in a set of three, three times in a set of two. Joining those five
additional clicks costs one observed hit and 43/6 expected hits.
The net gain is **37/6**, all from one decision.

Only segments 287, 292 and 294 can lower the supplied score, by at
most 37, 28 and 6 sixths respectively. In a post hoc check (`f44c4fa`),
we fixed one predecessor's short/long status at a time, keeping segment
totals. Of 31 nonfinal rows with nonzero weight in those segments,
**2742 alone** prevents a drop to half: keeping its link short raises
the minimum from 73/179 to **110/179 (61.45%)**. No single one of
these restrictions protects 80%. This identifies a priority for blind
review if continuous audio becomes available. The next step is to
check the assignment and possible echoes across that gap without
showing the reviewer these scores. One encounter cannot establish
reception, individual identity or a biological pause. Keep T03 open.

### How the bounds are checked

Visit noninitial starts in time order. Track the unused ends close
enough to make a short link, and the number of short links used so
far. For the per-start control use a 600 ms horizon throughout.
Older available ends can never become short again. Their identities
no longer affect the score, and their count follows from how many
ends have passed and how many links have been used. For each state
keep the lowest and highest accumulated weight and a path to each.
Every assignment has a path in this calculation. Fill older slots
with the earliest unused ends and check every resulting assignment.

For return counts the weight is one for a hit and zero otherwise.
For the matched score each permissible short successor of an eligible
row adds at least three clicks, so every success there becomes a miss.
Weight each row by its successful matched forecast minus all successful
peer uses at their respective click numbers, in sixths. Subtract the
sum over short links from 179. Check the extremes by joining entire
chains. A separate reverse-time implementation matched all 211 peer
uses, 67,536 links across 12 assignments, both sets of bounds in all
17 segments, the three-link example and all 31 one-row minima.

## Two rules that never see the score

After our bounds, [@vezmenov's #226](https://github.com/vezmenov/whales2human/blob/96148477563691255bff228b9b02aa65ccf084a7/theories/current/birth-layers.md)
reported how often two rules chose the same next row as the original
labels. We [specified](ending-interval-audit-plan.md#what-if-we-use-the-two-published-timing-rules)
a comparison with #167 in `b02c6fd`. Both rules can change first
and last rows and short-gap totals, so the fixed-total bounds above
do not apply to them.

Visit each segment in start then file order. Reuse an available
track (its last click is at or before this start), creating the next
number only when none is free. Take the lowest free number or the
most recently freed track, ties to the lowest number. No W01 decision
enters either assignment. The question is whether the marked ending
still yields at most two further clicks under the same recursive
600 ms joins, for both forecasts and their peers.

| Assignment | Positive follow-ups after hits | Same next row / 77 | Under 600 ms | Raw hits / 84 | Matched / 76 | Expected | Excess retained |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Supplied | 77 | 77 | 15 | 64 | 57 | 33 | 144/179 = 80.45% |
| First free | 78 | 68 | 20 | 59 | 52 | 31⅔ | 122/179 = 68.16% |
| Recently freed | 78 | 49 | 21 | 58 | 51 | 31⅔ | 116/179 = 64.80% |

Both rules give 87 tracks instead of 103. We reproduce #226's
positive-interval counts. Two links have a zero gap for first free,
three for recent reuse. Joining or breaking at these ties changes
none of the scores. First free recovers 5,490 of 5,731 labels.
That agreement still allows five matched successes to become misses.

| S05 line | Supplied next | First free next | Recently freed next | What changes |
| ---: | ---: | ---: | ---: | --- |
| 4231 | 4236 | 4236 | 4232 | Recent only |
| 4373 | 4379 | 4375 | 4375 | Both, also a peer for 2291 |
| 4395 | 4398 | 4396 | 4396 | Both |
| 4447 | 4450 | 4449 | 4449 | Both, also a peer for 4436, 4688 and 5668 |
| 4545 | 4549 | 4548 | 4573 | First only |
| 4961 | 4964 | 4964 | 4962 | Recent only |
| 5662 | 5665 | 5664 | 5664 | Both |

These are all the lines whose success changes as a forecast or
peer. All are in CETI23-292 except 5662 in CETI23-294. In either
rule four peer successes disappear, each worth one third. This
offsets 1⅓ of the five or six lost hits. Line **4447** alone costs
one observed and one expected hit, cancelling exactly. Line 2742
keeps 2743 in all three readings. Its large effect in the bounds
above requires a change these rules never make.

**Removing a segment also changes the peer sets.** We rebuilt them
for every omission. The supplied assignment retained 65.05–90.55%
and reached 80% in 11/17 omissions. First free retained 54.37–78.05%
and recent reuse 51.46–74.39%. Both stayed above half and below 80%
in **every** omission. All three minima omit CETI23-287. Omitting
CETI23-292 leaves 47 matched forecasts: 82/109 retained as supplied,
76/109 under both other rules. One extra miss on 5662 remains.
All denominators were positive. These are sensitivity checks, with
no independent dates or evidence that one assignment is correct.
Keep #167's no verdict and the original W01 count.

## Replay

Use Python 3.11+ with the standard library, [S01](../SOURCES.md#s01-dominica-dialogues)
from Sharma et al., Project CETI and DSWP (2024), and the original
[S05](../SOURCES.md#s05-birth-encounter) Haifa annotations from Aluma
et al., Project CETI and DSWP. The source ledger gives versions, credits,
links and terms. The script checks the launch hashes and, as regression
checks added after counting, the selection and transition totals. No source rows
redistributed. Keep the optional `--details` output local.

```sh
python3 -I experiments/ending_interval_audit.py \
  "$D/S01/sperm-whale-dialogues.csv" "$D/S05/Haifa_annotations.csv" --package --funnel
python3 -I experiments/ending_layers.py "$D/S05/Haifa_annotations.csv" --policies
```

`--funnel` adds the three follow-up checks above; the last column counts
successors with fewer than three clicks among eligible pairs.
`primary` is the largest tag per day. `empty-both` is the reconstruction;
`direct-both` retains its rows but refuses to bridge deletions. `edge`
gives sample, predecessor and successor lines, both states and interval
in nanoseconds. `drop` gives filter, stage, retained and removed lines.
`skip` gives sample, predecessor, actual next and substituted next line.
The agent checked the replay separately using fixed-point decisions,
SQL window functions and rational medians. Across ten overlapping
selections it matched all 27,704 transitions, 561 filter removals and
49 skipped-successor flags. These are counts of computational checks.

The second command prints segment counts and omissions, then changes
in sixths by segment (zero for per-start constraints). `keep` gives
segment, predecessor, supplied successor, short flag, weight and
lowest possible excess in sixths. Add `--details` to obtain the
assignments. `link` lists segment, cutoff, per-start flag, side
(0 minimum, 1 maximum), predecessor and successor. For `scorelink`
the cutoff is 600 ms and the side refers to the **loss** of excess.
`peers` gives the forecast line, number of gaps observed and peer lines.

`--policies` appends the comparison with #226. `retained` gives the
omitted segment or `all`, rule, join-at-zero flag, issued and matched
counts, then two sets of four (raw hits, matched hits, expected and
excess in sixths) before and after joining, and percent retained.
`use` gives the rule, flag, forecast line, scored line (itself or a
peer) and the two success indicators, supplied then reassigned.
`--details` includes unchanged uses, each `track` assignment with
successor (0 if absent) and all `rebuild` peer lists. An independent
check assigned tracks with priority queues, ranked peers in integer
time and counted remaining clicks directly. It matched 17,193 row
assignments, 1,770 uses, 1,344 rebuilt forecasts and 108 score rows.

For the [length comparison](ending_controls.py) use the same two CSVs:

```sh
python3 -I experiments/ending_controls.py \
  "$D/S01/sperm-whale-dialogues.csv" "$D/S05/Haifa_annotations.csv" --details
```

Expect 104 summary lines, 1,688 with details. `start` counts hits,
positive lags and hits with a baseline. `pool` lists scored, missing
among positive lags, distant fallback, uses, distinct controls, reused
controls, peak uses, ratios above one, median and original median on
the retained hits. `support` gives original and in-band counts, strict
median, maximum pairs and both extremes for longer hit lags. `case`
gives group, hit line, length, lag in ns, fallback flag, exact ratio
and control lines. `assign` gives the hit and both chosen controls
(zero for unmatched). Row numbers include the header.

The script sends one unit per pair along the cheapest available
augmenting path. Charging one for longer hit lags minimizes their
count; charging for every other outcome maximizes it at the same
size. No pair crosses an omitted block. A second calculation used
the SQL intervals, rational medians and dynamic programming over
sets of used controls. After including singleton streams in the
checker (S01 hit 2322 has no edge), all 1,688 lines agreed. Both
extrema also matched exhaustive assignment on all 512 three-by-three
graphs with four lag patterns each.

Add `--swaps` for eight more lines. `swap` gives the number of
candidate exchanges (3 on S01, 246 on S05), maximum pairs, counts
before and after, then the two hit and two initial control lines.
`fixed` lists the other hit:control pairs. The search tries to
complete each proposed exchange to the required size and score,
stopping at the first example. A separate search by control instead
of by hit checked both examples and found alternatives in the same
S01 window and in a different S05 segment.
