# Does one role finish the other's click pattern?

**None of 177 adjacent pairs in 2014–16 or 24 in May 2018
matched a whole earlier rhythm when joined.** In 161 and 19
pairs respectively, both parts already matched familiar patterns
separately. The most tempting case, a five divided into two
short calls, could never score here. The shortest eligible
combination had seven clicks.

[T02](shared-rhythm.md) · [#3844](https://github.com/DenisSergeevitch/whales2human/pull/3844)
· @dKosarevsky with Codex · 27 December 2026 · exploratory audit.
[Plan before scoring](https://github.com/dKosarevsky/whales2human/blob/0f195c7acf479b6b87741acc35c7ec7522cc2e35/experiments/finish-for-me/plan.md)
and [later challenges](../../experiments/finish-for-me/plan.md).
[Choosing a coda](coda-choice-summary.md) · [Ending guide](ending-guide.md).

## What would count as a completion?

A coda is a series of clicks. Take two consecutive annotated
series with different local role labels. The second must begin
10 ms to one second after the last click of the first. Read
all clicks together, preserving the pause at the switch. Could
this be the rhythm of a single longer series? This differs from
[reconstructing one event across tags](../failed/row-splice.md)
or [assigning hidden continuations](spliced.md).

Use 4,877 earlier series of 4–10 clicks from 83 dates in
2005–12 ([S01](../../SOURCES.md#s01-dominica-dialogues)).
Every gap must be within 25% of its counterpart in one
equal-length series on each of at least two reference dates.
A different example may match on each date. We know the row
boundaries and final counts retrospectively. We cannot tell
that a speaker intended a longer series or heard the other.

| Check | 2014–16 [S19A](../../SOURCES.md#s19a-retagged-deployment) | May 2018 [S04](../../SOURCES.md#s04-may-recordings) |
| --- | ---: | ---: |
| Eligible, combined length at most ten | 177 | 24 |
| First part fits given total length | 20 | 4 |
| First part and pause fit | 2 | 0 |
| Both interiors fit if pause ignored | 2 | 0 |
| All gaps fit, even on one reference date | 0 | 0 |
| All gaps fit after allowing tempo change | 2 | 0 |
| Both parts fit separately as complete series | 161 | 19 |

On S19A lines 399→400, four clicks plus a 198 ms pause
fit the opening of a nine on three dates. B's five clicks
ruled out all three. At 1081→1082 both interiors fit but the
632 ms pause would have to shrink to at most 214 ms. The
other such pair (3154→3155) needs 511 ms reduced to 368 ms
or less. These bounds come from intersecting the acceptable
pauses across two dates, with the interiors held fixed.

### Could the test have recognized a split?

Split intact later series at the middle and put them back
without changing time. This checks library coverage. It cannot
check whether both fragments would have been marked in the field.

| Clicks | Earlier examples | S19A joined | Intact recognized | S04 joined | Intact recognized |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 7 | 320 | 1 | 20/55 | 0 | 47/52 |
| 8 | 179 | 8 | 42/62 | 0 | 1/8 |
| 9 | 132 | 38 | 23/44 | 13 | 3/7 |
| 10 | 61 | 130 | 3/15 | 11 | 0/1 |

In particular 126 S19A and nine May joins were two fives.
[S01 has only nine gap columns](../../SOURCES.md#s01-dominica-dialogues).
Ten is a recording-table limit. Below ten the contrast remains
0/47 and 0/13. The smallest tolerances permitting a two-date
match were 37.11% (S19A lines 899→900) and 56.24% (May
140a sheet 16, lines 22→21 in time order). These post-score
minima come from taking the smallest maximum relative error
per date and the second smallest across dates.

Using the longer S19A library instead, excluding the query's
date group, no complete match arose in either collection.
Of 219 and 37 changes before the cap, 200 and 34 had their
combined length represented in at least two reference groups.
The other 19 and three cannot be tested at that length.

## What happens at a different speed?

On lines 1878→1879 and 2832→2833, two fives fit a ten
if the earlier gaps are compressed to at most 75.3% and
58.1% respectively. Each pair can use one common multiplier
across two dates. Both fives in each pair already fit as
separate calls. The pauses were 88 and 69 ms.

Replace B's interior by every other series of the same role
and count in the conversation, keeping the pause. Average
matches within a query then sum. At recorded speed both
real and substitute hits were zero on the 169 supported S19A
and 23 May pairs. Group differences and all omissions were
zero. Earlier donors alone gave the same on 144 and 21.
With tempo free, **two vs 1.90 expected** on S19A and zero
vs .33 in May. The strict comparison has a floor at zero.
It cannot distinguish a specific rule against completion
from simply having no feasible matches.

### What if one click is missing or extra?

After scoring, allow a missing click anywhere inside one gap
including the pause. Require one placement that works across
two dates. No hit in the 47 and 13 pairs with room under the
cap. Deleting a click instead gave three S19A hits, all on
2 March 2015, and none in May. All three join the annotated
types 4R2 and 1+1+3 in either order. Remove click eight at
399→400 or 448→449, or click four at 451→452, numbering from
one in the joined pattern. There is no independent evidence
that any of those clicks should be removed.

## A weaker reading of four plus one

What if B's first click alone can finish a five, even as B
continues? This was chosen after seeing the length distribution.
Every four-click A admitted some fifth click. The actual pause
worked in 12/22 and 1/9. B continued in all 13 hits. Both rows
already fit separately in 11 and one of those hits. Eleven of
the 12 S19A pauses and none of the May hits exceeded 150 ms.
A three-click A plus two opening clicks of B yielded 0/4 on
S19A and had no May opportunities.

Changing B's interior cannot affect four plus one. Instead
transplant pauses from other clean changes within the same
conversation and ordered roles. Each row uses only queries
with a donor. Entries give hits / queries and expected hits.

| Donor restriction | S19A | S04 |
| --- | ---: | ---: |
| All | 5/10 vs 4.65 | 1/8 vs 1.40 |
| Same B count | 5/10 vs 5.00 | 1/8 vs 1.33 |
| Same A count | 5/9 vs 4.67 | 0/6 vs .33 |
| Earlier only | 5/8 vs 2.83 | 0/5 vs .50 |

All supported S19A contrasts here come from one date.
These encounters do not resolve who completes a five. Seek
continuous, localized audio retaining even one- and two-click
attempts, with boundaries assigned independently of the rhythm.

## Replay and limits

Pratyusha Sharma and colleagues with Project CETI and DSWP
([S01](../../SOURCES.md#s01-dominica-dialogues)), Maor Assayag,
Shane Gero, Orr Paradise and Roee Diamant's retagged DSWP
table ([S19A](../../SOURCES.md#s19a-retagged-deployment)), Guy
Gubnitsky, Yaly Mevorach, Gero, David F. Gruber and Diamant's
worksheets ([S04](../../SOURCES.md#s04-may-recordings)).
Separate data terms unclear. No raw material redistributed.

Python 3.10+ with NumPy 2.3.5 and xlrd 2.0.2 as tested on
Python 3.14. Run from root. Inputs checked by SHA-256, no
manual scoring.

```sh
D=../finish22
python3 -I tools/originals.py get "$D" '^experiments/inputs[.]sha256: (S01/DominicaCodas[.]csv|S19A/.*[.]csv|S04/.*[.]xls)$'
python3 -I tools/originals.py get "$D/S04" '^experiments/sensor-shape[.]sha256: sw140b_Coda_(19|21|26)[.]xls$'
python3 -I experiments/finish-for-me/run.py "$D"
python3 -I experiments/finish-for-me/challenge.py "$D"
```

Summary vectors count two-date support by length, prefix,
prefix plus pause, interiors, scaled and full, then any-date
full hits. An independent scan using sorted click events and
scalar gap comparisons recovered all 256 pre-cap pairs, zero
full matches, both scaled hits, the three deletion hits and
the main pause substitutions.

S19A had 3,041 rows in 185 blocks on 14 dates. Of 1,830 role
changes, 435 touched flags, 544 overlapped, three were too
close, 629 too far, 42 over ten. Counts in register order
(090b+091b and 133a+134a grouped) were 2, 5, 2, 105, 7, 16,
24, 5, 4, 4, 2, 1. In May 17 sheets gave 399 rows after
excluding three overlapping views, eight without roles and
two disputed. Of 229 changes three touched flags, 76 overlapped,
113 were too far and 13 over ten. Twelve scored per date,
possibly one encounter. No assumption of independent animals.

Zero full matches remained when excluding third-row overlap
(143 and 23), requiring pauses over 150 ms (131 and 20),
omitting 061b (72) or three conflicting tags (151), relaxing
the screens (186 and 24), or adding disputed sheets (29).
Same-role neighbours gave 0/3 and 0/5. Roles can pool callers,
and echoes, masking, missing clicks and mistaken boundaries
remain possible. These counts apply to the observed rows only.
