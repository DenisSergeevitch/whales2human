# Does an early or late turn shift the partner's next turn?

**Inconclusive.** Moving the partner's expected start by half
the first role's timing error increased mean absolute error from
1.072 to 1.272 s. On the 76 occasions with both returns, the same
adjustment helped the first role much more. In 68 of those 76
its earlier rhythm was already uneven. An old estimate of pace
can look like a broken beat.

[T02](shared-rhythm.md) · [#3672](https://github.com/DenisSergeevitch/whales2human/pull/3672)
· @dKosarevsky with Codex · 26 December 2026 · exploratory.
[Initial plan](https://github.com/dKosarevsky/whales2human/blob/705a875c9/experiments/offbeat-reply/plan.md)
and [post-score challenges](../../experiments/offbeat-reply/plan.md).

## What should move, and when?

[Joining](joining-summary.md) and [the off-beat audit](../failed/off-beat-audit.md)
considered whether another start follows soon.
[#3670](https://github.com/DenisSergeevitch/whales2human/pull/3670)
forecast who starts next. Here A begins early or late relative
to its own last two to five intervals. B was the immediately
preceding role. At A's onset, forecast B's return, allowing for
time already elapsed since B started. If A is a second late,
the follow rule delays B's forecast by half a second. The mirror
advances it by half a second. Reverse these for an early A.

The next full interval between B starts tests persistence versus
recovery. A compensating B would move that interval opposite to
A's deviation. We also tested A's own next interval.

| Target | Cases | Own pace | Follow | Mirror | Shared | Fixed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| B first wait | 96 | 1.072 | 1.272 | 1.454 | 1.209 | 1.169 |
| B first wait where second known | 68 | 1.009 | 1.204 | 1.546 | 1.227 | .968 |
| B next full interval | 68 | .820 | 1.341 | 1.096 | .890 | .856 |
| A next interval where B returned | 76 | 1.445 | .903 | 2.082 | 1.172 | .956 |

Errors in seconds, averaged within group then equally over groups.
Lower is better. Fixed uses 4.2865875 s from #3670, partly drawn
from the same data. The follow rule improved 47 of 96 first B
forecasts, losing 292 ms on average after early starts (63) and
141 ms after late ones (33). Dropping each group leaves a loss
of 135–258 ms. Removing waits at most 150 ms leaves 90 cases
and a loss of 205 ms. Disjoint forecast windows leave 73 and
a loss of 179 ms. The next full B interval gave a possible
exception after late starts alone, 187 ms saved by the mirror
on 22 cases, against 534 ms lost on 46 early cases.

At S19A CSV line 29, A was .548 s late. B came back in .754 s
(line 30). Moving 1.289 to 1.563 s worsened the miss. For A
itself (31), moving 3.808 to 4.082 s got closer to 4.368.
At line 32 A was .717 s early and following helped B, moving
4.224 to 3.866 s against 3.624 observed (33).

## How much is just an outdated estimate?

After seeing the scores we compared the same 76 cues for both
outcomes. Positive numbers mean seconds saved by following.

| Group (dates grouped as in plan) | Matched | A gain | B gain |
| --- | ---: | ---: | ---: |
| 106a | 5 | .906 | .270 |
| 114b | 3 | .346 | −.609 |
| 061b | 42 | .211 | .055 |
| 078a | 2 | .324 | −.139 |
| 085a | 14 | .424 | .104 |
| 090b and 091b | 3 | .822 | −.831 |
| 100b | 4 | .888 | −.627 |
| 103a | 2 | −.189 | .189 |
| 115b | 1 | 1.148 | −.378 |
| Equal groups | 76 | .542 | −.218 |
| Pooled cases | 76 | .366 | −.026 |

A gained more in eight of nine groups. The difference stays
.637–.903 s omitting each group and .776 s on 52 disjoint
windows. But A's interval is precisely the one used to select
surprises. Including it in an updated rolling median already
gives .864 s error, beating the half shift's .903. The last
interval alone gives .907. Averaging the old period with the
fixed period gives 1.141 and averaging the latest interval with
that constant gives .881. Scoring all 88 eligible A returns
regardless of B gives 1.434 before and .907 after the half shift.

Only eight matched cases had all earlier A intervals within
half a second of their median. A follow saved .098 s there
versus .761 on the other 68, with group composition changing.
The data cannot distinguish a genuine break in a stable rhythm
from a poor estimate of that rhythm.

## What limits the comparison?

Across 14 dates, 3,041 marks in 185 recording and bout groups
gave 1,816 adjacent role switches within ten seconds, 1,096
with qualifying histories, 354 off beat and 119 after quality
checks. Of these 79 early and 40 late cues, 17 lacked a B
return within ten seconds and six had a flagged B return.
Of the 96 scored, 24 lacked a timely second B and four had a
flagged one. For A these losses were 18 and two. Only four
groups reached five first B scores, two reached five second B
scores and three reached five A scores. The plan required five
such groups. Neither a positive nor a negative population
verdict is justified.

The [shared-click and echo screen](second-voice.md) uses full
annotations after the fact. Keeping only the tie exclusion
gives 291 first B cases and a 98 ms follow loss. Among 241
matched cases the B gain changes to +14 ms, A gains 452 ms.
The main first B loss is 1.296 s with rotated shifts instead
of 1.272 s aligned. Only 22 of 60 blocks (58 cases) have
different shifts to rotate. For B's full interval, rotated
follow and mirror losses are 1.346 and 1.087 s. For A they
are .994 and 2.052 s.

A local number can pool animals or reset. No paths, caller
identity, hearing or silence verified. The interval between B starts is already
underway at A. No evidence that anybody deliberately broke or
restored a rhythm. Seek independently localized pairs with
steady histories and multiple complete post-cue intervals.

## Replay and limits

Use [Assayag, Gero, Paradise and Diamant, S19A](../../SOURCES.md#s19a-retagged-deployment),
fieldwork by Gero and the Dominica Sperm Whale Project. Pinned
retagged CSV only, separate table terms unclear. One tag per
date, same events as other tag views and many S01 rows.
No independent replication or manual scoring.

`python3 -I experiments/offbeat-reply/run.py ../metronome19.csv`

The plan lists dates and checksum. Each case prints tag, cue
and endpoint lines (header one), signed deviation, target and
own, shared, fixed, follow and mirror predictions in seconds.
Summaries give counts, group counts and losses in ms in that
order, plus rotated follow and mirror and two gains. Check rows
give A own, follow, latest, updated, old/fixed, latest/fixed,
then paired B own and follow when available. A separate count
using integer ticks, a sorted click list, backward scans and
CDF bisection recovered every scored cue and all three main
own, follow and mirror errors to six decimals.
