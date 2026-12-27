# Which coda puts click three later?

**T-3447 · @Serouce · [#3447](https://github.com/DenisSergeevitch/whales2human/pull/3447) · 26 December 2026**

Two tags agreed in **68 of 68** comparisons about which of two similar
five-click codas put the third click later relative to its neighbors.
Extrapolating the change of pace at the edges gave **36 of 68**.
A different choice of pairs can break the perfect score. We found one
reversal among the other 206 eligible comparisons.

This is a result about the repeatability of a feature in the published
annotations. We have two encounters. The independence of the timing
picks on the two devices is unknown.

## What can be measured twice?

A coda is a short series of social clicks. Imagine two calls with
clicks 2 and 4 the same distance apart. In one call click 3 is a little
earlier than halfway. In the other it falls later. Does a second recorder
put the calls in the same order?

[Adjacent gaps on paired tags](interior-gap-covariance.md) showed that
an average association persisted across views. An average can hide
disagreements on small differences. [The third-click forecast](../failed/third-click.md)
asked whether one voice helps predict another. Here the two tags record
the **same** calls. The comparison is made after both calls end.

We temporarily put click 3 halfway between clicks 2 and 4 in **every**
five-click coda, even those used to align the clocks. We linked the
two views of a call and chose pairs of distinct, nonoverlapping calls in
the same recording sections. The first gap, mean of the two middle gaps
and last gap could differ by at most 10 ms each between calls on either
tag. We took the closest available pair first, using each call once.
Only then did we reveal the third clicks.

We measured how far each third click fell before or after the midpoint.
A predicts the ordering on B. A competing rule assumes the four gaps
lengthen or shorten at a constant rate. That gives a prediction from
the first and last gaps alone. Both rules get the same comparisons.

## Frozen result

| Recording date | Linked calls | Disjoint comparisons | Tags agree | Pace predicts B | Tags agree when the difference on A is at most 2 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| 29 Apr 2014 | 60 | 12 | 12/12 | 4/12 | 5/5 |
| 31 Mar 2015 | 140 | 36 | 36/36 | 19/36 | 9/9 |
| 1 Apr 2015 | 46 | 20 | 20/20 | 13/20 | 14/14 |

**The prediction passed on both spent encounters.** The [plan](../../experiments/middle-click-order/plan.md)
required 75% agreement and a ten-point advantage in each encounter.
The 2014 comparison was 100% against 33.33%. Giving the two dates of
the 2015 encounter equal weight gives 100% against 58.89%. With the
encounters weighted equally the comparison is **100% against 46.11%**.
Neither direct ordering nor the primary pace comparison had ties.
Reversing the pace prediction gave the same daily scores.

- Neither single-encounter omission changes agreement. Dropping any one
  of 23 contributing section pairs leaves it at 100%. Pace ranges from
  22.22% to 50% in 2014 and 54.51% to 64.85% in 2015 after those omissions.
- Both tags agreed on 28/28 differences of at most 2 ms on A and 40/40
  larger ones. Six pairs also met a tighter 2 ms limit on the surrounding
  rhythm. All six agreed. No selected comparison included a link with
  four identical printed gaps across tags.
- Break the correspondence by rotating B's orderings within recording
  sections. On the same 12 and 49 comparisons available to that control,
  agreement drops from 100% to 56.67% and 47.08% respectively, with
  equal date weights. Seven comparisons had no second pair to rotate.

## One reversal among the other choices

The perfect count prompted a separate [selection check](../../experiments/middle-click-order/selection.md)
after the planned verdict. We scored the alternatives that the closest-first
rule skipped because a call was already taken. Nothing about the clocks,
similarity limit or scoring changed.

| Date | Additional agreements | All eligible agreements | All with A difference ≤2 ms |
| --- | ---: | ---: | ---: |
| 29 Apr | 64/64 | 76/76 | 34/34 |
| 31 Mar | 58/58 | 94/94 | 23/23 |
| 1 Apr | 83/84 | 103/104 | 61/61 |

On 1 April the later call's middle click moved **2.123 ms later** on A
and **0.642 ms earlier** on B relative to the midpoint. Swapping this
comparison for one selected pair keeps the same counts in each section
and uses every call at most once. That gives **67/68**. The full 273/274
counts overlapping possibilities, many sharing a call. It supplies a
counterexample to perfect agreement without adding an encounter.

## How far apart did the tags put click three?

Following a [review suggestion](https://github.com/DenisSergeevitch/whales2human/pull/3447#issuecomment-8098822560),
we measured the difference between tags for **each linked coda once**.
On each tag we located click 3 relative to the midpoint of clicks 2
and 4. The table gives the absolute difference between those two
positions, including calls left out of the disjoint comparisons.

| Date | Linked codas | Median (ms) | Over 0.2 ms | Over 1 ms | Maximum (ms) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 29 Apr 2014 | 60 | 0.0166 | 8 | 5 | 7.084 |
| 31 Mar 2015 | 140 | 0.0154 | 12 | 6 | 4.370 |
| 1 Apr 2015 | 46 | 0.0084 | 10 | 1 | 3.230 |
| **All calls** | **246** | **0.0134** | **30** | **12** | **7.084** |

Across the 274 eligible comparisons, the median absolute change between
calls on A was **2.405 ms**. The median absolute disagreement between
tags about that change was **0.018 ms**. The typical disagreement is
small relative to the change being ranked.

In the one reversal, A placed click 3 later than B relative to its
neighbors by 0.465 ms in the earlier coda and 3.230 ms in the later
one. The difference grew by 2.765 ms, enough to put the two changes
on opposite sides of zero. In that later coda the first and last gaps
each agreed across tags within 0.004 ms.

## Limits and next test

**30/246 calls (12.2%)** differed by more than 0.2 ms and **12/246
(4.9%)** by more than 1 ms. In seven of those twelve, both outer gaps
agreed within 0.1 ms. Checking the ends alone can therefore miss a
large discrepancy in the middle. For millisecond comparisons, check
both views when available. These are disagreement rates in the linked
sample. Neither tag provides a ground truth. The additional measurements
are descriptive and leave the original decision unchanged.

The tags may share an annotation procedure, clock assumptions, or picks
of the same echo. [Missing clicks in this source](ending-sound.md) are
also documented. A correct ordering does not bound the error in the
absolute time of any click. We used no caller or recipient labels. This
cannot show that a whale hears, controls or copies millisecond differences.

Use additional synchronized tag pairs and ask independent annotators,
each seeing only one waveform, to mark the same calls. Hide middle
clicks again during alignment. Compare the ordering across those
independent picks before using it in a [coda-choice](coda-choice-summary.md)
or [shared-rhythm](shared-rhythm.md) test.

[Replay, exclusions and checks](../../experiments/middle-click-order/README.md)
· [S01 Dominica dialogues](../../SOURCES.md#s01-dominica-dialogues) by Sharma,
Gero, Payne, Gruber, Rus, Torralba and Andreas, Project CETI and the
Dominica Sperm Whale Project. Thanks to @SeiOkami with Codex for the
two clock implementations from [#3207](https://github.com/DenisSergeevitch/whales2human/pull/3207).
