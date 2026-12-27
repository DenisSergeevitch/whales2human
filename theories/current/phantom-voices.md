# How often could an apparent trio fit two voices?

[T02 · Shared rhythm](shared-rhythm.md) · [Joining guide](joining-summary.md) ·
@dKosarevsky with Codex · [#3867](https://github.com/DenisSergeevitch/whales2human/pull/3867) · 27 December 2026

**In 36 of 49 recorder views listing at least three callers, the marked
series could fit on two timelines.** In 35, simply letting several
numbers stand for one voice was enough. The timing would also allow
more animals taking turns. These counts cannot tell us how many trios
were really duets.

A second recorder reveals a different problem. In five of seven linked
groups, treating each local number as one fixed caller contradicts the
matches **even with unlimited callers**. Under the assumptions below,
at least one of the local assignments, matches or series boundaries
must give way. Counting an unfamiliar number as a new animal entering
the conversation is risky.

## What would rule out two?

This exploratory audit follows [#3862](https://github.com/DenisSergeevitch/whales2human/pull/3862),
where four apparent new arrivals already had active numbers on another
tag. Earlier work found [possible groupings](four-sources.md) and
[two paths](path-count.md) on selected March 31 material, and
[triple spans](../../experiments/third-coda/three-way-results.md)
on March 2. Here the denominator covers every eligible recorder block
and each coda stays intact. [Moving individual clicks](single-tag-edits.md)
or [changing which arrivals are direct](direct-worlds.md) can change
the answer. We knew those results before the [first plan](https://github.com/dKosarevsky/whales2human/blob/324ade2ed155562188eb68a5a99196187007d7d1/experiments/phantom-voices/plan.md).
The [full plan](../../experiments/phantom-voices/plan.md) separates
the later cost, control and unlimited-caller checks.

For each of 3,933 series in [S19A](../../SOURCES.md#s19a-retagged-deployment)
take the time from the first to the last marked click. Assume each series
comes from one source and that a source finishes a series before starting
another. Two spans sharing positive time on one recorder must then use
different streams. Touching ends are allowed. A stream is a possible
timeline for one voice. No caller is assigned from the tag's location.

Keep numbers local to Tag, REC and Bout. Of 269 blocks, 104 list one
number, 116 list two, and 49 list three to nine (33 list exactly three).
Try to place each number on a fixed stream for its entire block.
If this fails, let separate series under a number use different streams.
Overlapping pairs must always go on opposite streams. Three spans
covering the same instant defeat even this second test. We also counted
the fewest entire rows to drop to avoid triples, always removing the
latest end among three active rows. This preserves the most room for
later starts.

| S19A, original membership | Whole numbers fit | Must split a number | Two cannot fit | Rows to drop for a free fit |
| --- | ---: | ---: | ---: | ---: |
| All 49 views | 35 | 1 | 13 | 30 |
| At least three numbers used twice or more | 26 | 1 | 11 | 28 |
| Without March 2 | 27 | 1 | 2 | 5 |
| Without the [flagged tags](../../tools/known-faults.md) specified in the plan | 15 | 1 | 1 | 4 |

Two of the 35 need only one stream. Ignoring global exchange of stream
names, only 11 of the 35 have a unique assignment. The others have
2, 4, 16 or 32 assignments (18, 4, 1 and 1 blocks respectively).

**One view separates the tests.** On March 26, 2015, the 79 rows of
sw085a002_9376 bout 16 never overlap three at a time. Yet 1 overlaps 2
ten times, 1 overlaps 3 twelve times and 2 overlaps 3 four times.
See CSV lines 1751–52, 1778–79 and 1783–84, counting the header as one.
No pair of numbers can merge. Allowing one number to split suffices.
At least four rows must depart from their number's preferred stream.

Of the 13 raw failures, 12 reach three simultaneous spans and one
(starting at line 1336) reaches four. All are concentrated on two dates.
The ten contributing dates below give counts in the same three categories.

| Date | Whole | Split | Cannot fit |
| --- | ---: | ---: | ---: |
| 2014-04-16 | 5 | 0 | 0 |
| 2014-04-29 | 2 | 0 | 0 |
| 2015-03-02 | 8 | 0 | 11 |
| 2015-03-19 | 2 | 0 | 2 |
| 2015-03-26 | 1 | 1 | 0 |
| 2015-03-31 | 7 | 0 | 0 |
| 2015-04-01 | 2 | 0 | 0 |
| 2015-04-10 | 3 | 0 | 0 |
| 2016-04-12 | 4 | 0 | 0 |
| 2016-04-24 | 1 | 0 | 0 |

Leaving out one date at a time gives 29/42 to 28/30 feasible with free
assignment (69–93%). This is sensitivity to the dates observed. Views
can cover the same exchange, so there is no independent-trial interval.

## When two recorders disagree

Use @lemonleks's [#3074 matches](../../tools/coda-pairs.md) as proposed
equalities between series. Keep non-part matches with at least four
aligned clicks (443 across S19A). Join blocks connected by those links,
retaining smaller partner blocks. Ten of the 49 views enter seven
groups. The other 39 give 27 whole, one split and 11 failures.

With the links switched off on identical groups, six groups allow
whole numbers. The group starting at lines 1336, 1477, 1478, 1482,
1486 and 1489 already fails with free assignment (12 links).
With the links on, only 2071/2356 still allows whole numbers (13 links).
The other five fit two streams only if numbers can split.

**Why adding a third voice cannot fix these five.** On March 31 the
two series at 2029 and 2030 overlap on tag 090a, so numbers 2 and 1
there must differ. But 2029 matches 2314, and 2032 (also number 1)
matches 2317. Both matches lead to number 3 on 090b. Keeping numbers
fixed would force the two overlapping series onto the same stream.
Each of the five groups contains such a two-link contradiction.

| Blocks by first line | Fewest links to remove, any number of streams | Fewest row exceptions for two, all links kept | Fewest links to remove, stricter matches |
| --- | ---: | ---: | ---: |
| 2029 / 2314 | 3/28 | 4/58 | 1/20 |
| 2084 / 2369 | 10/33 | 10/68 | 8/23 |
| 2163 / 2451 | 12/41 | 12/89 | 7/27 |
| 2237 / 2524 / 2545 | 4/23 | 4/54 | 3/14 |
| 3536 / 3631 | 2/24 | 2/49 | 0/16 |
| **Five changed groups** | **31/149** | **32/318** | **19/100** |

The first four groups come from March 31, 2015, the last from April 29,
2014. The #3862 examples at 2095 and 2176/2182/2185 belong to groups
2084 and 2163. Restricting to equal click counts and every gap within
2 ms (`usual_rule`) resolves the only April group. Thus all four
remaining contradictions under that rule come from one date.

The columns solve different problems. For fixed numbers, collapse labels
connected by matches and check for overlap inside a class. Recursively
break a conflicting chain at every possible edge, charging all repeated
matches on that edge. The script also prints **31 disjoint pairs of
incompatible links**. Each pair needs at least one removal regardless
of caller count, and a two-stream assignment achieves that bound. The
stricter panel has 19 such pairs. These are counts of links, not counts
of independent mistakes. One pooled label could affect many links.

Alternatively keep every link. Choose a preferred stream per number and
flip each connected component of series to minimize disagreements.
Count each recorder row separately, even for matched series. The 32
exceptions are the minimum under this model. Neither calculation
identifies which annotations or matches to change.

Including all 455 non-part matches leaves group membership and outcomes
unchanged. We also applied [#3335's lag bound](../../experiments/path-count/plan.md)
within each paired block. Of 174 links in all seven groups, 149 had
three or more uniquely matched clean clicks. Allowing 6 ms/s plus 2 or
4 ms for changes in relative delay gave no internal link conflict and
changed no classification. These are assumed bounds. We never compare
absolute time across recorder clocks.

## Could a few ambiguous clicks produce the triples?

Keep the same 49 views. The screen removes 541 marks within 1 ms of
a mark on another row of the same tag and excludes both rows of
[the five known echo pairs](second-voice.md), allowing overlap between
the exclusions. Trimming removes the first and last remaining click
of each row. A row with fewer than two marks contributes no overlap.

| Spans used | Views with spans from at least three labels | Whole | Split | Cannot fit | Rows to drop |
| --- | ---: | ---: | ---: | ---: | ---: |
| Raw | 49 | 35 | 1 | 13 | 30 |
| Screen | 49 | 35 | 3 | 11 | 24 |
| Trim raw ends | 48 | 39 | 4 | 6 | 8 |
| Screen then trim | 48 | 41 | 4 | 4 | 5 |

Removing evidence can make two streams easier to fit. With original
links held fixed, the screen alone or followed by trimming leaves all
seven linked classifications unchanged. After both operations the
minimum link removals also stay at 31 and 19.

These are the largest surviving three-way intersections per failing
view. Each involves three different numbers. The last column starts
from the screened rows **before** trimming and counts the fewest
additional clicks one must remove to dissolve this particular triple.

| Tag | Three lines | Common time after both operations | Clicks |
| --- | --- | ---: | ---: |
| 061b | 418–420 | 146.5554 ms | 3 |
| 061b | 859–861 | 177.6385 ms | 2 |
| 061b | 1169–1171 | 204.5579 ms | 3 |
| 078a | 1357–1359 | 178.1571 ms | 3 |

None of these twelve rows has a second view in #3074. Unknown echoes,
mixed series or a source interleaving two patterns remain possible.

**A control that failed.** One of 116 two-number blocks also has a raw
triple (3608, 3610, 3611). As [#446](audience-identity.md) notes, line
3608 has a stray 6.95 s in ICI40. Its first four gaps already sum to
the stated five-click duration of 1.1542763 s. Ignoring that field,
omitting all count-mismatched spans (396, 1637, 1802, 3608), or using
the supplied Duration throughout restores 116/116 whole fits in each case.
None of the three changes alters a classification among the 49.

**Alternate annotation.** [S01](../../SOURCES.md#s01-dominica-dialogues)
gives 3,840 series in 219 exact REC blocks, including one 731-row
block on 061b. Of 33 with at least three numbers, raw and screened
give 27 whole, one split and five failures. Trimming with or without
the screen gives 29, one and three. Only 32 raw and 31 trimmed blocks
retain three numbers with positive spans. Of 98 two-number controls,
97 fit whole and one fails on raw spans. Grouping and annotations
differ on overlapping recordings. We keep the counts separate.

## Replay and limits

From the repository root with Python's standard library (tested on
3.14.4), fetch the two [pinned tables](../../experiments/inputs.sha256)
outside the checkout. The scripts check their SHA-256 digests and the
match list. There is no manual scoring.

```sh
D=../before24
python3 -I tools/originals.py get "$D" '^experiments/inputs[.]sha256: (S19A/.*[.]csv|S01/sperm-whale-dialogues[.]csv)$'
python3 -I experiments/phantom-voices/run.py "$D"
python3 -I experiments/phantom-voices/checks.py "$D"
```

Look for `multi S19A raw` (35 whole, 13 impossible, one split),
`family 4` (five whole-to-split changes), `chain` and `disjoint pairs`
(the minima above), and `triple` (four witnesses). Codex designed
and ran the audit. A separate implementation checked parity by
union-find, counted simultaneous spans directly, optimized row
deletions by dynamic programming and checked the unrestricted costs
by integer programming. These checks agree on the same recordings.

Credit to the Dominica Sperm Whale Project for fieldwork, Maor
Assayag, Shane Gero, Orr Paradise and Roee Diamant for
[S19A](../../SOURCES.md#s19a-retagged-deployment), and Pratyusha Sharma
and colleagues with Project CETI and DSWP for
[S01](../../SOURCES.md#s01-dominica-dialogues). Separate data terms
remain unclear. No source tables are redistributed.

This is a full-block annotation audit on reused dates. It supplies
no prospective cue, identified recipient, measured hearing, silence
or response. A decisive check needs independent caller tracks and
direct-arrival assignments throughout the same bouts. Prioritize
the four triple intersections and the conflicting March 31 matches
before treating a new number as a third animal joining.
