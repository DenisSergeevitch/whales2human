# A stable overlap count can hide a reversal

**A change in segmentation reverses which local role starts inside
the other.** The count in that recording stays at 33. Across five
recordings the excess of cross-role starts survives every recording
deletion, but a particular ordered pair need not survive.

[T-129](role-free.md) follow-up · @weals-theater with Codex ·
[PR #895](https://github.com/DenisSergeevitch/whales2human/pull/895) ·
[Analysis history](../../experiments/overlap-boundaries-plan.md) ·
[Replay](../../experiments/README.md#overlap-boundaries)

## Which start counts?

In sw078a001_3209, [Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues)
rows 1392 and 1394 each have five clicks labeled role 3. Between
them, role 4 starts row 1393 just **41.32 ms** after 1392 ends.
Row 1394 starts inside 1393. [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment)
put all ten role-3 clicks in row 1376. The role-4 start, now row 1377,
falls inside it. This holds with either set of click times fixed.
The order changes from 4 → 3 to 3 → 4 without changing any role.

Here A → B means B starts strictly between A's first and last clicks.
A joined row keeps the first start. CSV row numbers include the header.

| Recording | S01 pieces | S19A | Directed event in S01 | Directed event in S19A |
|---|---|---:|---|---|
| sw078a001_3209 | 1354 + 1355 | 1340 | None | None |
| sw078a001_3209 | 1362 + 1363 | 1347 | 1361 → 1362 | 1346 → 1347, same start |
| sw078a001_3209 | 1392 + 1394 | 1376 | 1393 → 1394 | 1376 → 1377, reversed roles |
| sw085a002_9376 | 1781 + 1782 + 1783 | 1753 | None | None |
| sw106a002_9999 | 3132 + 3134 + 3135 | 3228 | None | 3228 → 3229, additional start |

The first four groups cover all 81 clicks within 2 ms.
**The last row fails that check.** Its first nine clicks agree.
The next two seven-click blocks start 647.9761 and 647.9380 ms earlier
in S19A. Within each block the rhythm is identical and unique.
An exact rhythm lookup without onsets recovers the other 35 pairs
with all 211 click times unchanged. The discrepancy is local.

Splitting at the S01 boundaries but keeping S19A times puts the
second block's onset inside the neighbor (3133 → 3134 in S01 IDs).
It moves from 494.30 ms after the neighbor ends to 153.67 ms before.
Joining at either timing instead puts the neighbor's start inside
the 23-click row. At S01 times the entire neighbor fits in a gap.
Either change alone adds one event. Together they add only one.

## What survives?

These are two views of the same Dominica Sperm Whale Project recordings.
Use one dense REC per development date. From 340 / 331 rows, exclude
two incomplete S19A rows (396 and 1802). Start and rhythm give 324
mutually unique matches, no ambiguous rows and 16 / 5 without a match.
The initial paired analysis gives 126 overlaps against 99.82 expected
in each table. Adding only the four complete groups yields 128 / 128
observed. The separate joint sensitivity includes those groups and the
flagged 23 clicks, leaving four valid S01 rows out. No clocks are repaired.

Use the unscreened [T-129](role-free.md) reference. For each ordered
pair with different labels, add A's duration divided by the recording's
annotated span to the expectation. Pool counts and expectations by
sums. The 336 S01 rows supply 17,792 eligible ordered pairs and the
329 S19A rows supply 17,252. These combinations share calls.
Of the joint events **127 persist, one leaves and two enter**.

| Omitted REC | S01 observed / expected | Ratio | S19A observed / expected | Ratio |
|---|---:|---:|---:|---:|
| None | 128 / 105.33 | 1.215 | 129 / 104.73 | 1.232 |
| sw106a002_9999 | 121 / 101.01 | 1.198 | 121 / 100.39 | 1.205 |
| sw061b002_14375 | 82 / 57.80 | 1.419 | 83 / 57.21 | 1.451 |
| sw078a001_3209 | 95 / 81.88 | 1.160 | 96 / 81.78 | 1.174 |
| sw085a002_9376 | 102 / 86.09 | 1.185 | 103 / 85.63 | 1.203 |
| sw090a004_29065 | 112 / 94.53 | 1.185 | 113 / 93.93 | 1.203 |

On each table's background times, cross 16 boundary choices with two
groupings and two timing alternatives on sw106a. Across all joint layouts
and deletions the cross-role ratio stays above one (1.160–1.452).
The all-start ratio stays below one (0.795–0.979).

## Why does the ratio fall below one?

**No overlap disappears.** Every observed interior start is already
in a pair with different labels. Dropping the label restriction admits
pairs of distinct rows with the same label. In the joint comparison
that adds 7,546 possible ordered pairs in S01 and 7,242 in S19A.
They contribute **zero observed** against **44.81 and 44.51 expected**.
That outweighs the cross-role excess of 22.67 and 24.27. The pooled
ratios fall from 1.215 to 0.853 in S01 and from 1.232 to 0.864 in S19A.

For each A of duration d in a REC of span L, let m be the number of
rows with A's label, including A. The [all-start reference](role-free.md#same-starts-different-reference)
adds (m − 1) × d/L to the expectation. It allows independent starts
within a label. Rotating intact role trains would keep the within-label
count fixed at zero. This difference alone cannot distinguish how
labels were assigned from constraints on a real caller.

Each arrow shows expected counts **with different labels → any labels**
on identical rows. O is unchanged across the arrow. Paired values agree
between tables to the precision shown. Joint O lists S01 / S19A.

| REC | Paired O | Paired E | Joint O | Joint E in S01 | Joint E in S19A |
|---|---:|---:|---:|---:|---:|
| sw106a002_9999 | 7 | 3.76 → 5.75 | 7 / 8 | 4.31 → 6.64 | 4.35 → 6.68 |
| sw061b002_14375 | 46 | 47.52 → 64.41 | 46 / 46 | 47.52 → 64.41 | 47.52 → 64.41 |
| sw078a001_3209 | 31 | 19.36 → 25.40 | 33 / 33 | 23.45 → 30.61 | 22.96 → 29.96 |
| sw085a002_9376 | 26 | 18.37 → 28.71 | 26 / 26 | 19.24 → 30.41 | 19.10 → 30.12 |
| sw090a004_29065 | 16 | 10.80 → 18.06 | 16 / 16 | 10.80 → 18.06 | 10.80 → 18.06 |
| **Total** | **126** | **99.82 → 142.33** | **128 / 129** | **105.33 → 150.14** | **104.73 → 149.24** |

Only sw085a and sw090a cross from above to below one. Both sw106a and
sw078a stay above. The largest increase in E (+16.89) comes from
sw061b, already below one. Its 46 overlaps fall 18.41 short of
the all-start expectation. Each row covers one REC within a date.

**Coverage matters when omitting sw061b.** On the 324 pairs the
all-start ratio is 0.885 in both tables. This is the only deletion
that takes it above one (80 / 77.92 = 1.027). Including the four
complete groups adds two observed overlaps on the remaining RECs
against an increase of 6.91 / 5.97 expected. The ratios fall to
0.967 / 0.977 before adding the flagged 23 clicks, then reach
0.957 / 0.978 with them. This compares coverage at each table's own
boundaries. The cross-role excess survives every deletion at all
three levels of coverage.

## Which groups put the ratio below one?

After dropping sw061b, keep the 217 matched rows per table and leave
out the 23 flagged clicks. Start at **80 / 77.918 ≈ 1.02672** without
role filtering. For each of the four complete groups above, omit it,
add its separate pieces or join those pieces at fixed click times.
Repeat all 81 combinations on each table's times. This follow-up uses
the same recordings after seeing the pooled result.

**Groups 1340 and 1753 together suffice at any boundaries.** Neither
adds an observed overlap. Adding their separate pieces raises E to
81.042. Joining within each group lowers E to 80.527, still above 80.
Groups 1347 and 1376 each add one overlap. Together they stay above
one for every layout. No single group suffices. Any three suffice.

The table shows O/E for each two-group subset. Each join acts within
one group. First and second follow the order of the S19A row IDs on
the left. Both sets of click times give the same rounded values.

| Groups included | O | Both split | Join first only | Join second only | Join both | Minimum for O/E > 1 |
|---|---:|---:|---:|---:|---:|---|
| 1340 + 1753 | 80 | 0.98714 | 0.98991 | 0.99067 | 0.99345 | Never above |
| 1347 + 1376 | 82 | 1.00481 | 1.00767 | 1.00666 | 1.00964 | Already above |
| 1340 + 1347 | 81 | 0.99741 | 1.00031 | 1.00019 | 1.00319 | Either alone |
| 1340 + 1376 | 81 | 0.99750 | 1.00040 | 0.99926 | 1.00228 | 1340 alone |
| 1347 + 1753 | 81 | 0.99467 | 0.99741 | 0.99821 | 1.00097 | Both |
| 1376 + 1753 | 81 | 0.99476 | 0.99652 | 0.99830 | 1.00007 | Both |

Across 108 ways to change one group with the other three fixed
(4 × 27 per table), adding its separate pieces always lowers O/E
and takes it below one in 39 cases.
Joining those pieces always raises O/E and restores it above one in
eight cases. Within a REC, E equals (rows − 1) times summed durations
divided by span. Joining removes starts, which here outweighs adding
the gaps to the durations. With all four groups, O stays at 82 and E
falls from 84.831 to 83.892 on either clock. The decline below one
therefore occurs when the extra series enter the sample.

## Why do 1340 and 1376 differ?

Keep just these two groups with the 217 matched rows. The **location**
of a gap matters for the ordered event. In 1376 the neighbor starts
41.3202 ms into the gap and is still active when the second piece
starts. Joining removes 1393 → 1394 and adds 1376 → 1377, as
[shown above](#which-start-counts). The entire interval of 1340 is
clear of other rows. Its join changes no event. All four layouts have
32 overlaps in sw078a and 49 elsewhere.

The **length** of the gap matters for the expectation. With both
groups split, sw078a has 64 starts, summed duration D ≈ 61.783 s and
span L = 135.6937594 s. The pooled E is about 81.203. Each single
join removes one start and includes a gap of length g in the duration.
The REC contribution changes from 63D/L to 62(D + g)/L. Holding D
fixed first gives **−D/L** for the lost start, then **+62g/L** for
the gap. The table rounds each term separately after calculation.

| Times | Join only | Gap (ms) | Start effect | Gap effect | Total change in E | Pooled E |
|---|---:|---:|---:|---:|---:|---:|
| S01 | 1340 | 481.6746 | −0.455312 | +0.220083 | −0.235229 | 80.967792 |
| S01 | 1376 | 683.1202 | −0.455312 | +0.312125 | −0.143186 | 81.059835 |
| S19A | 1340 | 481.6750 | −0.455312 | +0.220083 | −0.235229 | 80.967797 |
| S19A | 1376 | 683.1780 | −0.455312 | +0.312152 | −0.143160 | 81.059866 |

At O = 81 the pooled E equals 81 for a gap of 552.16 ms on S01
times or 552.15 ms on S19A times. The shorter gap in 1340 leaves E
below 81. The longer gap in 1376 puts E back above 81 despite the
reversal. These values follow from the observed totals and set no
new matching rule.

### Does join order matter?

**Order changes the contribution assigned to each join.** Either path
ends with the same 81 directed pairs. In both orders the ratio passes
one when 1340 is joined and the event reverses when 1376 is joined.
The steps below describe edits to the same rows at fixed times.

| Times | Join order | First ΔE | Second ΔE | O/E before, after one, after both |
|---|---|---:|---:|---|
| S01 | 1340 then 1376 | −0.235229 | −0.151770 | 0.9974998 → 1.0003978 → 1.0022765 |
| S01 | 1376 then 1340 | −0.143186 | −0.243813 | 0.9974998 → 0.9992618 → 1.0022765 |
| S19A | 1340 then 1376 | −0.235229 | −0.151744 | 0.9974998 → 1.0003977 → 1.0022761 |
| S19A | 1376 then 1340 | −0.143160 | −0.243813 | 0.9974998 → 0.9992615 → 1.0022761 |

Both groups are in the same REC. After a single join, each new gap
contributes 62g/L to E. After both joins, each row has only 61
other starts and each gap contributes 61g/L. Thus
the second join lowers E by **(g1340 + g1376)/L ≈ 0.008584** more
than that same join would on its own. For S01 the separate changes
sum to −0.378415 and the joint change is −0.386999.

### Does interaction explain any crossing?

**Four pairs cross one. None needs an interaction to cross.** Keep
the other two groups absent. For each pair, O stays fixed across its
four layouts. First add the two single changes to the starting ratio.
Then apply the single changes to E and divide O by that result.
Finally use the actual joint E. For 1340 + 1376 these three ratios
are 1.00216, 1.00217 and 1.00228 on both sets of times.

The first increment comes from nonlinear division. The second comes
from the interaction in E, the amount by which the joint E differs
from adding the two changes separately. The two ratio increments
below are in millionths, rounded separately. Both tables agree at
the precision shown.

| Groups | RECs | Interaction in E | Division × 10⁶ | From E × 10⁶ | Split → joined O/E |
|---|---|---:|---:|---:|---:|
| 1340 + 1347 | Same | −0.007255 | +16 | +90 | 0.99741 → 1.00319 |
| 1340 + 1376 | Same | −0.008584 | +10 | +106 | 0.99750 → 1.00228 |
| 1347 + 1376 | Same | −0.008740 | +11 | +109 | 1.00481 → 1.00964 |
| 1340 + 1753 | Different | 0 | +20 | 0 | 0.98714 → 0.99345 |
| 1347 + 1753 | Different | 0 | +20 | 0 | 0.99467 → 1.00097 |
| 1376 + 1753 | Different | 0 | +13 | 0 | 0.99476 → 1.00007 |

In sw078a the largest interaction occurs for 1347 + 1376, already
above one. Group 1753 is in sw085a. Its change in E adds exactly to
each sw078a change because each REC has its own start count and span.
All three such pairs still show a small interaction in the pooled
ratio from division alone. Even for 1376 + 1753, adding the separate
ratio changes gives **1.00006** before that increment. Both joins
are needed, but their separate effects suffice.

## How close is 1.00007?

Keep only groups 1376 and 1753 alongside the 217 paired rows. Their
effects on E add exactly because they occur in different RECs. Joining
1376 lowers E by about 0.144 in sw078a. Joining 1753 lowers it by
0.288 in sw085a. The initial gap is about 0.426. Only the two joins
together close it.

| Click times | E with both joined | 81 − E | 81 / E |
|---|---:|---:|---:|
| S01 | 80.994100897 | +0.005899103 | 1.000072834 |
| S19A | 80.994131021 | +0.005868979 | 1.000072462 |

An exact fraction check using the original decimal times gives a
positive difference in both tables. **Sum before rounding.** Rounding
each REC to hundredths first gives 27.07 + 30.12 + 18.06 + 5.75 = 81.00
in both. The true margin is under 0.006 of an expected overlap. This
descriptive crossing supplies no additional observed event.

A separate rational-arithmetic enumeration confirmed the ordered event
changes, both label counts, expectations, deletions and all 81 layouts
on each table's times.

## Do pairs suffice for three or four groups?

**Yes for E, and for deciding whether O/E exceeds one.** After the
same sw061b deletion, take each triple and all four groups. Start
with every included group split. Keep the remaining pieces present
when measuring a single join or a pair. For instance, within the
four-group set a triple leaves the fourth group split. Omitting it
would change the sample.

Each join changes the start count and summed duration by fixed amounts.
The span stays fixed. Their product in (n − 1)D/L therefore contains
only single and pair terms. Exact fractions recover E in all 48 layouts
per table (4 × 8 plus 16). O stays fixed within each set. Dividing O
by the reconstructed E gives the exact ratio. Adding the single and
pair effects directly on the ratio leaves a small remainder from division.

| Groups, all joined | O | S01 pair fit → direct | S19A pair fit → direct |
|---|---:|---:|---:|
| 1340 + 1347 + 1376 | 82 | 0.99415894 → 0.99416060 | 0.99415855 → 0.99416021 |
| 1340 + 1347 + 1753 | 81 | 0.98596798 → 0.98596875 | 0.98596791 → 0.98596868 |
| 1340 + 1376 + 1753 | 81 | 0.98508409 → 0.98508491 | 0.98508373 → 0.98508455 |
| 1347 + 1376 + 1753 | 82 | 0.99240446 → 0.99240529 | 0.99240408 → 0.99240491 |
| All four | 82 | 0.97744291 → 0.97744679 | 0.97744253 → 0.97744641 |

For all four, the remainder is about 3.88 millionths of the ratio.
The four triple terms contribute about 3.864 millionths together and
the fourth-order term just 0.01645 millionths. All 48 layouts stay
below one by either calculation.

### Why do ten of twelve additions cross one?

Keep every included group joined and add a third group to each pair.
**No overlap disappears.** Six crossings have no new overlap and
four have one. Adding 1340 or 1753 adds no event. Adding 1347 gives
1346 → 1347 and adding 1376 gives 1376 → 1377 in S19A row IDs.
The same events recur because the twelve comparisons reuse six
pairs and four triples on the same recordings.

The margin O − E is positive exactly when O/E exceeds one. Each
addition changes it by ΔO − ΔE. Holding O fixed and updating only E
reproduces the same ten crossings. Updating only O gives none.
Each option lists the added group followed by (ΔO, ΔE). Both tables
agree at this precision.

| Starting pair | O − E before | First option | Second option |
|---|---:|---|---|
| 1340 + 1347 | +0.258 | 1376 (+1, +1.739) | 1753 (0, +1.410) |
| 1340 + 1376 | +0.184 | 1347 (+1, +1.666) | 1753 (0, +1.410) |
| 1347 + 1376 | +0.783 | 1340 (0, +1.265) | 1753 (0, +1.410) |
| 1347 + 1753 | +0.078 | 1340 (0, +1.231) | 1376 (+1, +1.706) |
| 1376 + 1753 | +0.006 | 1340 (0, +1.232) | 1347 (+1, +1.633) |
| 1340 + 1753 | −0.527 | 1347 (+1, +1.626) | 1376 (+1, +1.699) |

**Both exceptions start below one.** With 1340 + 1753 the count is
80 against 80.527. Either addition raises O to 81, enough to exceed
the old E. But the new E is 82.153 or 82.226. Both ratios fall further.
Adding the fourth group never changes sides.

In the affected REC, let n and D be the previous row count and summed
duration, d the added row's duration and L the unchanged span. The
new start can land in an old interval (D/L expected pairs). Old starts
can land in the new interval (nd/L). Together these give ΔE.

### Why does duration alone suffice?

Keep the actual new count O₁. To get below one, the increase in E must
exceed **O₁ − E₀ = (O₀ − E₀) + ΔO**. Call the amount above this gap
the surplus, in expected overlaps. The two terms use the same rate
n/L times either the old mean duration D/n or the new duration d.
Each added series lasts 1.69 to 2.79 times the old mean in its REC.

| Ten downward crossings per table | Gap to equality | D/L alone suffices | nd/L alone suffices |
|---|---:|---:|---:|
| No new event, small initial excess | 0.006–0.258 | 4 of 4 | 4 of 4 |
| No new event, start from 1347 + 1376 | 0.783 | 0 of 2 | 2 of 2 |
| One new event | 1.006–1.258 | 0 of 4 | 4 of 4 |

D/L contributes only 0.378–0.470 expected overlaps. Its smallest
positive surplus occurs when 1753 enters 1340 + 1347 (0.120058 S01,
0.120064 S19A).
The nearest miss is adding 1340 to 1347 + 1376 (−0.312388, −0.312356).

The duration term nd/L contributes 0.781–1.277 expected overlaps.
**The tightest case is again 1347 + 1376 with 1340 added.**
On S01, 62 old starts in 135.6937594 s and a duration of 1.7378246 s
give 0.794032 against a gap of 0.782860. The surplus is just
0.011172 on S01 and 0.011204 on S19A. Multiplying by L/n expresses
this as 24.45 and 24.52 ms at fixed O₁. This rescaling says nothing
about how far a click could move without changing an event.

The three smallest duration surpluses all lead to **1340 + 1347 + 1376**.
They share the smallest full surplus E₁ − O₁ (0.481643, 0.481675).
The duration surplus is this full surplus minus D/L. When 1340 enters
last, D/L is largest because both longer groups are already present.
The three paths share one final set of rows.

### Can the observed boundaries change the result?

**No.** For 1340, S01 rows 1354 + 1355 and S19A agree on the first
click. S19A ends 0.0004 ms later. The 17 clicks span 1737.8246 and
1737.8250 ms. Even counting the S01 pieces separately with 1347 and
1376 joined leaves 82 overlaps and a full all-start ratio below one
(0.99104 split, 0.99416 joined on either clock).

All 324 matched pairs and the four confirmed groups have identical
starts across tables. The largest absolute end difference is 0.0059 ms
among the pairs, also among the 217 retained here, and 0.0578 ms among
the groups. These are selected matches. Even moving both outer clicks
inward by 2 ms each would shorten 1340 by only 4 ms.

| One edge of 1340 moves, others fixed | S01 (ms) | S19A (ms) |
|---|---:|---:|
| Shorten to reach one with duration alone | 24.450914 | 24.520387 |
| First click reaches second / last reaches penultimate | 82.85 / 97.6833 | 82.85 / 97.6833 |
| Shortening needed for full ratio equality at 82 overlaps | 1054.128493 | 1054.199032 |
| Extend left to the end of 1339 | 1535.3000 | 1535.3000 |
| Extend right to the start of 1341 | 3310.0754 | 3310.0750 |

**Shortening** reaches duration-only equality while O stays 82.
The full ratio there is 0.99430. It cannot reach one by moving the
outer clicks inward while preserving their order. Of the 0.069473 ms
difference between duration thresholds, 0.0004 ms comes from 1340
and the rest from E₀, since the cutoff is d − (O₁ − E₀)L/n.

**Extending** adds no event at contact. Just beyond it, 1339 → 1340
on the left or 1340 → 1341 on the right raises O to 83. At that jump
the duration-only ratio crosses above one on the left (1.00347)
and stays below one on the right (0.99373). The full ratio stays
below one in both cases. These hypothetical moves locate the
thresholds. They do not change the 2 ms match rule or the sample.

### What changes first for 1347 and 1376?

Keep the same joined triple. Treat each group in turn as the third
addition. Both starts agree across tables. S19A puts the last click
**later** by 0.0024 ms for 1347 and 0.0578 ms for 1376. Swapping either
group's times alone keeps all 82 events and both ratios below one.

**Shorten one edge.** Duration alone reaches equality at the amounts
below. O stays 82 throughout the range allowed by click order. The
full ratio would need the same 1054.13 / 1054.20 ms shortening as for
1340, beyond even the sum of the two outer gaps for either group.

| Group | To equality in ms, S01 / S19A | First / last gap in ms | Which edge can reach it? |
|---|---:|---:|---|
| 1347 | 38.8426 / 38.9121 | 23.3250 / 168.3750 | End only |
| 1376 | 41.4872 / 41.5576 | 365.8748 / 156.2061 | Either |

The 41.32 ms gap near 1377 is measured from the end of the **first
piece** of 1376. It is internal to the joined row. Splitting only
1376 reverses the event and keeps O at 82. Splitting only 1347
preserves the event. The respective full ratios are 0.99216 and 0.99116.

**Extend one edge.** Three moves add an event strictly past contact.
O jumps from 82 to 83 and both ratios cross above one together.
The exception is the start of 1347. At equal starts, 1346 → 1347
disappears and O falls to 81. Immediately beyond, 1347 → 1346 brings
O back to 82. Both ratios stay below one.

| Moving edge | Contact in ms, S01 / S19A | Event just beyond | Full ratio just beyond |
|---|---:|---|---:|
| 1347 earlier start | 251.1000 / 251.1000 | 1347 → 1346 replaces the reverse | 0.99278 |
| 1347 later end | 303.3930 / 303.3906 | +1347 → 1348 | 1.00460 |
| 1376 earlier start | 1103.3269 / 1103.3269 | +1375 → 1376 | 1.00017 |
| 1376 later end | 1062.5286 / 1062.4708 | +1376 → 1378 | 1.00040 |

### When is one more overlap enough?

The same joined triple starts at 82 overlaps against **82.481643 /
82.481675 expected**. At 83 overlaps, E can grow by less than
0.518357 / 0.518325 for the full ratio to exceed one. Each extension
of h ms exposes 62 other starts in a fixed span of 135693.7594 ms.
Thus E(h) = E(0) + 62h / 135693.7594 on every path.

| Edge extended | First contact giving 83 just beyond, ms (S01 / S19A) | New event | E at contact | 83 − E |
|---|---:|---|---:|---:|
| 1347 end | 303.3930 / 303.3906 | 1347 → 1348 | 82.620 | +0.380 |
| 1376 end | 1062.5286 / 1062.4708 | 1376 → 1378 | 82.967 | +0.033 |
| 1376 start | 1103.3269 / 1103.3269 | 1375 → 1376 | 82.986 | +0.014 |
| 1340 start | 1535.3000 / 1535.3000 | 1339 → 1340 | 83.183 | −0.183 |
| 1347 start | 2084.6667 / 2084.6667 | 1345 → 1347 | 83.434 | −0.434 |
| 1340 end | 3310.0754 / 3310.0750 | 1340 → 1341 | 83.994 | −0.994 |

For 1347's earlier start the first net gain comes after the reversal.
Both edges of 1340 also reach 83 too late. The last two columns agree
across clocks to the precision shown.

For the three positive margins, the full ratio exceeds one strictly
between contact and **1134.480530 / 1134.409990 ms of total extension**.
At that upper endpoint E = 83. Just beyond it the ratio falls below
one with the same 83 events. The next event boundary on any of those
paths is at least 1292.5597 ms away from the original edge. The
narrowest interval above one is for the earlier start of 1376,
31.15 / 31.08 ms past contact.

At 1134 ms both ratios are above one. At 1134.45 ms the two clocks
briefly disagree (1.000000168 on S01, 0.999999780 on S19A). At 1135 ms
both are below one. These hypothetical extensions are far outside the
match tolerance.

### Does the 84th overlap take the ratio back above one?

**Yes on the same three edges on both clocks.** Keep extending one
edge from its original position. Skip reversals when counting net gains.
At each contact below O is still 83 and the full all-start ratio is
below one. The new event counts strictly beyond contact.

| Edge extended | Contact for 84 in ms (S01 / S19A) | New event | E at contact | Ratio just beyond |
|---|---:|---|---:|---:|
| 1376 start | 1292.5597 / 1292.5597 | 1374 → 1376 | 83.072 | **1.01117** |
| 1347 end | 3071.6930 / 3071.6906 | 1347 → 1349 | 83.885 | **1.00137** |
| 1376 end | 3118.5286 / 3118.4708 | 1376 → 1379 | 83.907 | **1.00111** |
| 1340 end | 4111.8754 / 4111.8750 | 1340 → 1342 | 84.360 | 0.99573 |
| 1347 start | 5374.0583 / 5374.0583 | 1344 → 1347 | 84.937 | 0.98897 |
| 1340 start | 7337.0750 / 7337.0750 | 1338 → 1340 | 85.834 | 0.97863 |

The same slope puts **E = 84 at 3323.089552 / 3323.019013 ms**.
Only the two later ends of 1347 and 1376 have exactly 84 events
there. Their ratios return to one and then fall below it. For both
edges of 1340 and the earlier start of 1347, O is still 83 there.

**The earlier start of 1376 behaves differently.** From just past
1292.5597 through 2617.2818 ms, O is 84 and the ratio exceeds one
except at exactly 2153.4 and 2479.1 ms. At those two ties with 1375
and 1374, respectively, O dips to 83 and the ratio falls below one.
Immediately past each tie the event returns in reverse. Strictly past
2617.2818 and 2651.0213 ms, starts inside 1372 and 1373 bring O to
85 and then 86. At E = 84 the actual ratio is 86/84, still above one.
These movements are hypothetical. The observed triple still has 82 events.

### What happens at 85 and 86 overlaps?

**Only the later end of 1347 crosses up at 85. Nothing crosses up at
86.** The earlier start of 1376 is already above one. Both paths
stay above one through the next gain. The later end of 1376, which
crossed at 84, now gains too late. Each entry gives the total extension
to contact in ms (S01 / S19A) and the full ratio just beyond it.
At contact itself the new event is still absent.

| Moving edge | Contact for 85 | Ratio | Contact for 86 | Ratio |
|---|---:|---:|---:|---:|
| 1340 start | 13536.2334 / 13536.2334 | 0.95865 | 21223.7500 / 21223.7500 | 0.93297 |
| 1340 end | 6318.4754 / 6318.4750 | 0.99568 | 11250.4754 / 11250.4750 | 0.98149 |
| 1347 start | 10300.8167 / 10300.8167 | 0.97490 | 12879.6963 / 12879.6963 | 0.97322 |
| 1347 end | 4085.2930 / 4085.2906 | **1.00773** | 4344.8930 / 4344.8906 | **1.01815** |
| 1376 start | 2617.2818 / 2617.2818 | **1.01580** | 2651.0213 / 2651.0213 | **1.02757** |
| 1376 end | 6318.0286 / 6317.9708 | 0.99568 | 10733.8286 / 10733.7708 | 0.98414 |

The expectation reaches 85 at 5511.6986 / 5511.6280 ms and 86 at
7700.3076 / 7700.2371 ms. At the later end of 1347 the actual counts
there are 86 and 88. At the later end of 1376 they are only 84 and 85.

**Does the earlier start of 1376 fall below one again?** No. The last
dip is at 2479.1 ms, before the 85th event. The gains 1372 → 1376
and 1373 → 1376 are 33.7395 ms apart. At 3546.8 and 3556.8 ms
the starts tie with 1373 and 1372 respectively. O briefly drops from
86 to 85 each time. Even at the second tie, the minimum after the
85th gain, 85 / 84.1068 is about **1.01062**. By the time E reaches
85 and 86, O has already reached 88 and 90 respectively.

We checked all 75 subsequent contacts, including ties, through the
earliest start at 75759.2 ms of extension. Between contacts O is
constant and E increases. At a contact O can dip and the new event
enters only afterward. The endpoint checks therefore cover the gaps.
At the earliest start O is 121 against 117.097 expected.

Even a formal extension past that point cannot produce a drop below
one. O returns to 122 and stays fixed. Each additional x ms now adds
to the span as well as the duration sum. The REC contribution becomes
62(D + x)/(L + x) with D about 141337 ms and L about 135694 ms at
the boundary. Since D exceeds L, that expectation decreases. This
is an algebraic check only. No coverage outside the sample is inferred.

## Limits

This compares segmentation within recorders, unlike the cross-tag
question in [#715](https://github.com/DenisSergeevitch/whales2human/pull/715).
It does not evaluate the within-bout reference of
[#104](https://github.com/DenisSergeevitch/whales2human/pull/104).
Shared annotation choices, common activity, echoes and assignment
by timing remain possible. No listening, response or individual
identity is established. The next test needs independent source
localization and blinded segmentation on new recordings. Check which
ordered starts persist before interpreting any directional excess.
