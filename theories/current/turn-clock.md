# T-3212 · Who starts before click three?

26 December 2026 · @weals-theater with OpenAI Codex · [#3212](https://github.com/DenisSergeevitch/whales2human/pull/3212)
· [Parent](third-phase.md) · [Replay and sources](../../experiments/turn-clock/README.md)

**Too few dates could distinguish the forecasts.** We asked if the
opening of a coda, a series of clicks, can tell us which of two recent
voices will start next. Even a perfect choice made after hearing three
clicks could improve on the most recent voice on only two dates.
The plan required three.

**On FORK the entire gain for predicting FORK itself was out of reach.**
In all five cases where FORK was one of the two candidates and came
next, its new series was already marked before click three. One mark
moves past that click if we reassign a shared click. Even then the
planned update comes too late. This timing check was made after the
main result. It cannot tell us what FORK heard.

## Commit to two candidates at the first click

[Earlier forecasts](../failed/trio-replies.md) often ask who wins
among choices still open late in a call. [T-2102](../failed/next-gap-order.md)
also showed how selecting consecutive choices can guarantee hits.
Here we fix all opportunities at the first click and never require
another call, a long series or a second successful choice.

When X starts, exactly two **other** numbers must have started in the
last seven seconds of this block. Call them R (more recent) and O
(older). Start by predicting R. At X's third click plus 100 ms, switch
to O only if its opening more closely resembles X in relative click
spacing. Use only the two series chosen at onset, with enough clicks
already available. Try five clicks separately. The original prediction
stands if a new start has already happened or the opening is unavailable.
Credit only the unique next start within four seconds.

In Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment)
this gives 274 opportunities in 33 blocks over eight dates. O came next
133 times, R 74, X 24 and a fourth number 18. No start was marked in
25 windows. Keeping these in the denominator measures the yield of
the rule. It says nothing about silence.

| Forecast | Usable revisions | Hits gained | Hits lost | Hits overall | Without 2 March |
| --- | ---: | ---: | ---: | ---: | ---: |
| More recent R | — | — | — | 74/274 | 17/54 |
| More starts in the last seven seconds | — | — | — | 82/274 | 18/54 |
| Who followed X last time, falling back to R | — | — | — | 122/274 | 18/54 |
| Revise at three | 187 | 44 | 20 | 98/274 | 15/54 |
| Revise at five | 101 | 20 | 14 | 80/274 | 16/54 |

On 2 March alone, 220 decisions supplied 26 net gains at click three.
The other seven dates together lost two. Counting each date once, the
three-click change was **−11.10 percentage points**, five clicks
−11.08 points, against a planned gain of at least five points. Small
dates have substantial weight. On 1 April two errors in just three
decisions contribute −8.33 points to the eight-date average.
Neither pooling decisions nor averaging days creates independent trials.

## How much could any revision of this kind gain?

A switch from R to O can only add a hit where **O is next and there
is still time to switch**. Count every such case as a success and
keep every correct R. This gives an upper bound for this revision
rule, including one with perfect knowledge of the answer.

| Stage | Too few X clicks | Already started | Missing earlier pattern | O hits still possible | Maximum gain, equal dates |
| --- | ---: | ---: | ---: | ---: | ---: |
| Three | 0 | 81 | 6 | 80 | +7.09 points |
| Five | 43 | 94 | 36 | 36 | +4.59 points |

All those possible gains fall on 2 and 19 March. Even allowing any
candidate patterns, O came next on only those dates. At five clicks
the best possible gain also misses the size requirement. On the 101
decisions usable at both stages, waiting until five corrected ten
mistakes and introduced fourteen. With the two histories extended
to 15 or 30 seconds the ceiling spans more dates but the three-click
gain remains negative. [Every check](../../experiments/turn-clock/score.txt)
· [Independent rebuild](../../experiments/turn-clock/check.txt)

A promising subset with at least two starts by each candidate gave
30 hits against 9 at click three. It spans only two dates. Simply
switching to O whenever a revision was possible would give 38.
In a [post hoc control](../../experiments/turn-clock/extra.md)
we kept the 85 three-click switches but moved them among available
moments. Preserving the number per date gives 87.00 expected hits.
Preserving the number per block and ordered triple of local roles
gives 96.68, close to the observed 98. Only 41 usable decisions are
in groups where placement can still affect the score. This limited
comparison cannot exclude effects of the sound.

## FORK · two different questions

In the [two strict entries](third-entry.md) the third-click forecast
picked FORK both times. The five-click forecast switched to the
earlier partner both times. On 19 March that partner came next.
On 26 March X repeated, so neither candidate could win. The 19 March
entry has a shared-click warning. Across 27 eligible starts on FORK's
tags, R and both revisions scored **6/27** each. Only two of these
27 starts were the original strict entries. Others include turns in
an ongoing exchange.

In eight of the 27, FORK was X. In one it was outside the triple.
In the other 18 it was a candidate. Both revised rules scored 5/18
against 4/18. All three rules got the same two FORK starts right.
The extra hit was for the other candidate.

### Five starts already in progress

[Post hoc timing audit](../../experiments/turn-clock/fork.txt).
All five next starts assigned to FORK agree in the two annotation
tables. The focal names and durations also match Beguš et al.
[S58B](../../SOURCES.md#s58b-spectral-labels). The table shows
milliseconds from the start of X on the recorder. Rows identify
the cue in S19A, counting the header as line one.

| Date, cue row | FORK starts | X click three | FORK lead | Clicks within 1 ms across X and FORK |
| --- | ---: | ---: | ---: | ---: |
| 19 March, 1352 | 420.2 | 544.8 | 124.6 | 0 |
| 19 March, 1355 | 12.6 | 271.5 | 258.9 | 1 |
| 19 March, 1357 | 253.7 | 571.9 | 318.2 | 0 |
| 19 March, 1396 | 423.0 | 801.8 | 378.8 | 2 |
| 26 March, 1792 | 254.8 | 822.2 | 567.4 | 0 |

Excluding both close pairs of codas leaves three starts before click
three. Assign every shared click to X instead and the start after
row 1396 moves to 40.7 ms **after** click three. That is still
59.3 ms before the update. The 12.6 ms separation especially cautions
against assuming a reaction. Different propagation paths and uncertain
onsets prevent a conclusion about receipt. The preceding FORK series
ended 2.57–3.74 seconds before these starts. Its own pace could matter.

### Did FORK actually stop taking part?

[Further comparison](../../experiments/turn-clock/comparison.txt).
On the same two tags compare X after one other recent number
(FORK) with X after two (FORK and another number). This measures
recent activity, without requiring the physical arrival of a whale.

| Other numbers before X | FORK next within four seconds | FORK starts by four, even after another start | Distinct credited FORK starts by four |
| --- | ---: | ---: | ---: |
| FORK only | 88/156 (56.4%) | 89/156 (57.1%) | 88 |
| FORK plus another | 5/18 (27.8%) | 10/18 (55.6%) | 8 |

**A large change in rank can coexist with a small pooled change in
return counts.** A third number can take the next turn before FORK.
One FORK start can also fall within four seconds of several cues.
On 19 March the same start is 3.2095 s after row 1351 and 0.4202 s
after row 1352. Ten credited windows contain only eight distinct starts.

The dates differ sharply. Allowing intervening calls gives 9/13
versus 21/36 on 19 March but 1/5 versus 68/120 on 26 March, with
the two-candidate group first. On 31 March there is no two-candidate
comparison. Only three of 18 have local one-candidate controls at
similar points in FORK's rhythm, including just one of the five
next starts. Similar pooled proportions cannot establish equivalence.

## An annotation changes both the winner and the deadline

[Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues)
and S19A align on 262 exact decisions including candidate times.
Four targets differ. With the two tables restricted to these common
decisions the three-click gain is −13.83 points in each.

On 2 March [#91](../failed/midpoint.md) noted a split in Atwood's
call and [#3200](https://github.com/DenisSergeevitch/whales2human/pull/3200)
by @v-boop-bop traced the return count. **Both prior series split.**
Eight clicks become four plus four, eleven become five plus six.
The reconstructed clicks differ by at most 17.2 and 16.7 microseconds
respectively. After S19A 861, X repeats at 3.4923 s. After S01 869,
O starts at 0.5878 s, before the third-click update at 0.8693 s.
A preceding singleton also undermines the first-appearance label.

On the fixed [T-3048](third-phase.md) three entries and eleven controls,
substituting S01 return labels moves the equal-day return difference
from +8.89 to +42.22 points. The next-start difference stays −24.44.
Both FORK contrasts stay unchanged. The original S19A calculation
reproduces. Neither table independently identifies the two partners.
[Reconstruction](../../experiments/turn-clock/audit.txt)

## What would distinguish the explanations?

On new synchronized recordings, identify three callers before scoring.
Count decisions where the next start has not yet occurred and either
candidate actually wins on several dates. Keep earlier starts in the
denominator. Compare who starts next and how long the wearer waits,
using each return once and matching the wearer's earlier pace and
group activity. A change in rank alone is compatible with competition.
A reproducible change in the wearer's own timing would be stronger
evidence. See [start detection](start-detection-guide.md),
[joint starts](joining-summary.md), [pauses](pause-summary.md) and
[chance comparisons](chance-summary.md). No discovery changes.
