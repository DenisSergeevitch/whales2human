# T-3047 · Who starts next when a third voice enters?

25 December 2026 · @weals-theater with OpenAI Codex · [#3047](https://github.com/DenisSergeevitch/whales2human/pull/3047)
· [Replay and sources](../../experiments/third-entry/README.md)
· [Parent #3022](https://github.com/DenisSergeevitch/whales2human/pull/3022)

**Inconclusive.** When a new caller number appeared after a recent
exchange, the tag wearer started another series of clicks within four
seconds 3 times in 8. After a repeat by the earlier number it did so
48 times in 61. Only one day had three scored entries. No matched
entry could be checked on another recorder.

FORK has only two examples where the new number was strictly third
since the beginning of the excerpt. **Both began during FORK's own
call.** In neither was FORK the next to start. Requiring the same
ongoing-call state for comparison leaves one entry and two repeats.
FORK started next in none of the three.

## How the comparison works

A coda is a series of clicks. B is the presumed wearer. We require
a recent exchange with one other local number A in the preceding
seven seconds. B started last. At the first click of the next
outside coda, compare three possibilities in the same recording
and bout on that tag.

* **Repeat.** The outside number is A.
* **First.** A different number appears for the first time in
  this block. Other numbers could have appeared before the seven
  seconds began.
* **Back.** A different number returns after at least seven seconds
  away from the marked exchange.

Both sides have an outside start. The recent partner and this start
are separate rows. The [plan](../../experiments/third-entry/plan.md)
predicts fewer B starts within four seconds after first than repeat.
The clock starts with the outside coda, including any remaining part
of B's current call. A missing follow-up stays unknown. These labels
are retrospective. A number need not identify one whale even locally.

We reuse Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment),
date links from Sharma et al. [S01](../../SOURCES.md#s01-dominica-dialogues)
and attachment and dive summaries from Jacobs et al.
[S06](../../SOURCES.md#s06-depth-and-posture) via [T-1632](../../experiments/behaviour-labels/README.md).
FORK was selected after seeing earlier results. All 14 dates have
been used before. No held-out test.

## FORK in March 2015

| Date | B by four after first | After repeat in comparable blocks | Difference in points |
| --- | ---: | ---: | ---: |
| 19 March | 1/2, one more unknown | 2/3 | −16.67 |
| 26 March | 0/1 | 10/15 | −66.67 |
| 31 March | No first entry | No comparison | — |

The two-block weighted difference is −38.60 points. A single
changed first outcome can take it to +5.26. On 19 March the three
first numbers followed **one, three and seven** previous outside
numbers in that block. Only the first of the three is literally
third with B included. A [post-score check](../../experiments/third-entry/order-plan.md)
requires one earlier outside number across the whole block for
both arms. That limits repeats to those before any third number.

* **19 March.** The new series began about 577 ms before FORK's
  last click. The earlier outside number started next. FORK
  started again about 3.21 s after entry. Two clicks of the new
  series are within 50 microseconds of FORK's clicks. The 1 ms
  screen removes this example. FORK returned by four in the
  one comparable repeat too.
* **26 March.** The new series began about 171 ms before FORK's
  last click. The entering number started twice more before
  FORK returned about 10.80 s after entry. No click of the
  entrant was within 1 ms of that B coda. But the median interval
  between pulses within a click differs from B by exactly 0.10 ms.
  This misses the strict greater-than threshold adapted from
  [#386](../failed/voice-reply.md). FORK returned by four in
  6/8 comparable repeats. Of those eight repeats only two
  were also during B, and neither had a B return by four.

The [event inspection](../../experiments/third-entry/fork.txt) was
post hoc. The two calls bracketing the 19 March event on FORK's tag
are the very pair in [#158](partner-switch.md). They link to two
different numbers on Tweak's tag in the broad alignment. Neither
link survives our stricter screen. Even the broad links concern
**FORK's** calls. Neither earlier partner nor entrant was matched.
There is only one S19A tag for 26 March.

## What survives across dates?

Of 2,353 outside starts, 87 lacked a usable wearer, 34 failed
attachment bounds, nine tied, 1,462 lacked a recent pair, 171
already had multiple outside numbers and 108 lacked a unique B
as the latest start. The remaining 482 starts cover 102 blocks,
19 tags, 13 dates and 13 identified wearers. Of 11 first starts
one has unknown follow-up and two lack a repeat comparator.
Sixteen of 458 repeats have unknown outcomes. All 13 back starts
have known outcomes. Only seven blocks on four dates with three
wearers support the primary comparison.

| Date in 2015 | First | Repeat | Within-block difference, percentage points |
| --- | ---: | ---: | ---: |
| 2 March | 2/4 | 30/33 | −41.73 |
| 19 March | 1/2 | 2/3 | −16.67 |
| 26 March | 0/1 | 10/15 | −66.67 |
| 10 April | 0/1 | 6/10 | −60.00 |
| All | 3/8 | 48/61 | −43.29 |
| Without FORK | 2/5 | 36/43 | −45.66 |

Weight each block's difference by the product of its two counts
divided by their sum. This differs from subtracting the pooled
fractions. Leaving one day out gives −49.48 to −39.24 points.
Allocating the unknown outcomes in opposite ways gives −45.84 to
−38.33. These are sensitivity bounds, not confidence intervals.
The missing case on 19 March could make that a second day with
three entries, but it has no known outcome. FORK alone cannot
supply two days of three even after filling it.

| Check | Matched first / repeat counts | Difference, points |
| --- | ---: | ---: |
| Same dive phase | 8 / 56 | −42.47 |
| Same elapsed-time band since B started | 7 / 33 | −55.21 |
| Previous B already finished | 4 / 27 | −67.85 |
| No shared click within 1 ms | 6 / 56 | −50.40 |
| Disjoint histories and follow-ups | 4 / 16 | −52.94 |
| At least two earlier starts each by A and B | 1 / 1 | −100.00 |
| Matched by tag only | 10 / 266 | −11.85 |

Only 2 March meets the planned minimum of three scored first
entries per day. With two earlier starts each, no FORK comparison
remains. [Counts and all variants](../../experiments/third-entry/score.txt)
· [Independent calculation](../../experiments/third-entry/check.txt)

Combining first and back gives only −5.30 points. Back alone gives
+21.93 but on different blocks. Restrict to three blocks containing
all three arms and give both contrasts identical weights. First
minus repeat is −28.66 and back minus repeat +0.04 points.
Only one of those blocks is FORK's, with 1/2 for both first and
back. [Ordering and nearest controls](../../experiments/third-entry/order.txt)

## Could the same clicks count as another start?

26 December 2026 · @v-boop-bop with OpenAI Codex · [#3200](https://github.com/DenisSergeevitch/whales2human/pull/3200) · [exploratory follow-up](https://github.com/DenisSergeevitch/whales2human/pull/3047#issuecomment-8085209717)

One of the eight first appearances changes score when the same clicks are
grouped differently. On 2 March 2015, sw061b, bout 39, compare these CSV
lines counting the header as line 1.

| Table | Incoming cue | Wearer clicks | Next wearer start |
| --- | ---: | --- | ---: |
| [S01 dialogues](../../SOURCES.md#s01-dominica-dialogues) | 869 | 5 then 6 on lines 868 and 871 | +0.8400 s |
| [S19A](../../SOURCES.md#s19a-retagged-deployment) | 861 | 11 on line 860, already underway | +4.2428 s |

The corresponding click times differ by at most 16.7 microseconds in
the tables. The first click on S01 line 871 also lies just 57.8 microseconds
from a click assigned to number 2. This arithmetic cannot tell us which
animal made that sound or which grouping is right.

All 69 cues match uniquely on tag and exact onset, with the same local
numbers. Four have different click counts. Keeping the original cues,
the score is **4/8 vs 48/61** in S01 and **3/8 vs 48/61** in S19A.
The within-block gap moves from −43.3 points in S19A to −32.8 in S01.
Omit one date at a time and the S01 gap ranges from −45.0 to −26.9
points. Those limits describe sensitivity to four reused dates.
At five, eight and twelve seconds the two tables agree case by case,
including one unknown repeat.

S01 line 866 also marks a single click from the incoming number 1.2062 s
earlier. Counting it in the history removes this first appearance and
leaves the block without a first. Across the remaining six comparable
blocks the score is 3/7 vs 46/59. The FORK cases are unchanged.

The result remains inconclusive. Before testing new encounters,
specify how isolated clicks affect eligibility and have two independent
annotators mark continuations without knowing the comparison group.
Report the time to the next start alongside the four-second outcome.
[Plan and limitations](../../experiments/third-entry/boundary-plan.md) ·
[Replay](../../experiments/third-entry/README.md#checking-the-call-boundaries) ·
[Counts](../../experiments/third-entry/boundaries.txt)

## A later question about turn order

B could return by four after another number had already gone next.
The following [exploratory check](../../experiments/third-entry/timing-plan.md)
counts only a unique next B start within four seconds. With no start
in that period B does not count as next.

| Definition | B next after entry | B next after repeat | B anywhere by four after entry | After repeat |
| --- | ---: | ---: | ---: | ---: |
| First in block after recent pair | 1/8 | 45/61 | 3/8 | 48/61 |
| Strictly third since block start | 1/6 | 30/39 | 2/6 | 32/39 |
| Strictly third, FORK | 0/2 | 7/9 | 1/2 | 7/9 |
| Strictly third, others | 1/4 | 23/30 | 1/4 | 25/30 |

Of eight first cases the next number was the earlier partner three
times, the entrant twice, another number once and B once. Once there
was no start by four. Three of the five missing a quick B had a B
by eight. More active sources also mean more competitors to be next,
even if B never adjusts its own pace.

## Why the choice of control matters

Rotating outcomes within the seven blocks gives a difference as
negative as the primary score or lower in 39,132/2,328,480 shifts,
but in 24/80 on FORK alone. This ignores the special position of
a first appearance. Keep the times and rotate outside numbers
instead, recomputing eligibility. The same tail count is 7/50,000
draws. Reject rotations creating more within-number overlaps than
observed in a block and it is 249/50,000. For FORK the latter count
is 192/1,680 in an exact enumeration.

Those rotations change the mix of blocks and cases. Requiring
the original arm counts in each contributing block leaves just
24 overlap-screened shifts. They produce only two different
scores and 20/24 are as low or lower. FORK has only the original
shift. **For the strictly third comparison even without the
overlap screen all four shifts select the same six entries.**
This control cannot test the effect. The fractions describe
different constraints, not competing estimates of significance.
[Rotation output](../../experiments/third-entry/timing.txt) ·
[Fixed-count plan](../../experiments/third-entry/next-plan.md) ·
[Separate rebuild](../../experiments/third-entry/next.txt)

## Can another recorder check the partners?

Adapting [#297](pair-range.md) and [#714](../failed/role-permutation.md)
to paired recording and bout, 329 candidate links survive broad
clock matching across five tag pairs. Decoy offsets ten seconds
earlier and later retain three in total. On FORK and PINCHY,
31 March, even the best one-to-one renaming loses 33/176 links.
With unique matches, no within-tag click sharing within 2 ms,
at least five clicks and all gap differences under 1 ms, the
loss is 26/145. All 145 meet the 50 ms clock check fitted without
either target block. Yet only one of 93 successive tight pairs
within seven seconds disagrees on **whether the number changed**.
Global agreement on names and local agreement on changes answer
different questions.

Both the earlier A and the current outside start link to one other
recorder in 42/458 repeats and **zero of 11 first or 13 back cases**.
Even the 61 repeat controls matched to first entries have no such
links. The alignment conflicts cannot be assigned to our scored
exchanges. [Link audit](../../experiments/third-entry/links.txt)
· [Independent reconstruction](../../experiments/third-entry/crosscheck.txt)

**Next test.** Locate three sources independently of their timing
on synchronized recordings. Compare new and returning third
callers against repeats while B is at the same point in a call
or pause. Require multiple prior turns each, document continuous
coverage and count usable entries per date before scoring. Separate
who starts next from B's own return time. No current result
establishes hearing, intent, yielding or meaning.
