# Does a late start delay the other role's turn?

**In 10 of 38 cases B had already started while A was running
late.** In eight, searching only after A picked a different B
turn. All eight switches turned an earlier-than-predicted B into
a later one. Where B was still pending, delaying the forecast by
half of A's delay **cost 195 ms** on average. These are annotated
starts. Whether one animal adjusts to another remains open.

[T02](shared-rhythm.md) · [#3682](https://github.com/DenisSergeevitch/whales2human/pull/3682)
· @dKosarevsky with Codex · 27 December 2026 · exploratory.
[Plan before scoring](https://github.com/dKosarevsky/whales2human/blob/c39c339c2a334b9688022d96591c10da3880a515/experiments/late-turn/plan.md)
and [later checks](../../experiments/late-turn/plan.md).
[Joining guide](joining-summary.md) · [S19A](../../SOURCES.md#s19a-retagged-deployment).

## Whose turn are we counting?

[#3672](https://github.com/DenisSergeevitch/whales2human/pull/3672)
forecast the next B **after** A, with B chosen at A's actual
start. It lost 141 ms on 33 late cases. On later recordings
[#3679](https://github.com/DenisSergeevitch/whales2human/pull/3679)
had no scored late cue after a steady run. Here we reuse the
first study's dates and ask about a turn due even if A is late.
Neither the sample nor the ten-second deadline is identical.

Project A's next beat from its median of two to five intervals.
Just before that beat, select the most recent other role B within
ten seconds. Both must have usable histories. A is late if it
starts over half a second but less than half a period after the
beat. Take B's first start from the beat through ten seconds later.
The own forecast uses B's recent period and time already elapsed
since B, conditional on a mark by the deadline.

For example, at CSV line 1633 A was 909 ms late. B had started
218.5 ms after the beat (line 1632), **690.5 ms before A**.
Keeping B's forecast fixed, its first start was 492 ms early.
Taking line 1635 instead made it 4.227 s late. Nothing about
the recording changed.

| Late A line | First B | Next B after A | First B minus forecast (s) | Replacement minus forecast (s) |
| ---: | ---: | ---: | ---: | ---: |
| 365 | 364 | 366 | −.827 | +2.991 |
| 494 | 493 | — | −.290 | — |
| 785 | 784 | 787 | −.740 | +9.086 |
| 791 | 790 | 792 | −.758 | +3.538 |
| 1101 | 1100 | 1102 | −3.448 | +.594 |
| 1633 | 1632 | 1635 | −.492 | +4.227 |
| 1775 | 1774 | 1776 | −.798 | +3.607 |
| 1790 | 1789 | — | −.631 | — |
| 1885 | 1884 | 1886 | −.232 | +3.522 |
| 3309 | 3308 | 3311 | −.164 | +8.997 |

Nine leads exceeded 150 ms. Seven B starts were already marked
within half a second of the beat, before A qualified as late.
No substitute was available for two. The common sample goes
from **16/36 to 24/36** later than forecast by replacement alone.
Choosing the next call after A answers a valid different question.

## Does the amount of delay help?

Mean absolute errors in seconds, weighting each date group equally.
Follow adds half of A's delay. Fixed uses 4.2865875 s from
[#3670](https://github.com/DenisSergeevitch/whales2human/pull/3670)
on overlapping data. Shared averages the two periods. Later
counts B starts after the own forecast at the indicated time.

| Clock and target | Later | Own | Follow | Fixed | Shared | Add .5 s | Subtract half |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Beat, original | 16/38 | 1.017 | 1.260 | .885 | .996 | 1.337 | 1.079 |
| Beat, common | 16/36 | 1.039 | 1.271 | .900 | 1.019 | 1.351 | 1.111 |
| Beat, replacement | 24/36 | 2.365 | 2.397 | 2.233 | 2.276 | 2.479 | 2.527 |
| A starts, B pending | 12/28 | 1.350 | 1.545 | 1.184 | 1.274 | 1.636 | 1.292 |
| Same, B over 150 ms later | 12/23 | 1.743 | 1.752 | 1.647 | 1.689 | 1.858 | 1.890 |

The beat rows use A's eventual delay in hindsight. Only at A's
start is that delay known. Recompute the remaining wait there
with the same deadline. On the 28 pending cases, follow helped
12 times. Its mean cost ranged from 146 to 264 ms leaving out
one group at a time. Removing close starts reduced the cost
to 9 ms and the omission range crossed zero. Pooling individual
cases gave only 2 ms cost on 28, versus 43 ms on all 38 at the
beat. Twenty cases came from one date.

A different definition matters too. B exceeded its **raw**
period by over .5 s in 21/38 versus 28/85 near-beat cases.
B can already be overdue at the projected beat. Matching on
block and ordered roles gave 27 contrasts. Relative to the
elapsed-time forecast B was 1.221 s earlier on average after
late versus near-beat starts. A post-score check omitting 100b reversed this to
.408 s later (two contrasts share control 3053). Neither
comparison establishes a response.

### Stability and concentration

| Group by tag | Cases | Own at beat | Follow |
| --- | ---: | ---: | ---: |
| 061b | 20 | 2.045 | 1.929 |
| 078a | 1 | .180 | .557 |
| 085a | 9 | 1.279 | 1.445 |
| 090b + 091b | 1 | .477 | .845 |
| 100b | 2 | 1.310 | 1.796 |
| 103a | 2 | 2.595 | 2.375 |
| 106a | 1 | .164 | .756 |
| 114b | 2 | .086 | .376 |

Only two groups reached five scores, five required. At the
beat, follow won 14/38. Rotating delays within conversations
and ordered roles gave 1.258 s vs 1.260 observed. Omitting any
one group left 193–309 ms cost. Without 061b it cost 294 ms,
without the three tags with conflicting wearer credits 225 ms.
Disjoint forecast windows left 33 cases and 234 ms cost.

With A steady (each gap within .5 s of its median), follow won
2/8, saving 15 ms (omissions −194 to +115 ms). With both steady
the two cases point opposite ways. At 785 B had already started.
At 1628 A was .530 s late and B followed 3.930 s later, 3.498 s
later than forecast at the beat. Following saved .265 s there.

**After scoring**, we allowed any common fraction of A's delay
from zero through one. Checking all target crossings, clipping
points and endpoints suffices because the loss is linear between
them. Zero was optimal on the original 38, the 28 pending and
the 23 with more than 150 ms remaining. Best possible savings
were 23 ms on the steady eight and 7 ms on the 36 replacements.
These bounds apply only to these histories and this rule.

Dropping click and echo checks while still excluding ties left
131 cases, 38 before A. On 125 common cases, replacement alone
changed half-shift **cost of 144 ms to saving of 141 ms**.
The optimum changed from zero to a full shift (234 ms saved).
On the 93 still pending at A the half shift cost 61 ms.

## Replay and limits

Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant's
[retagged table](../../SOURCES.md#s19a-retagged-deployment),
Dominica Sperm Whale Project recordings. Separate terms unclear.
No source data included. Save the linked CSV as
`../metronome19.csv` outside the repository. Python 3.10+ standard
library, SHA-256 checked, no hand scoring.

```sh
python3 -I experiments/late-turn/run.py ../metronome19.csv
```

Each summary gives count, groups, later than forecast, over
.5 s past raw period, wins, six errors in table order, signed
residual and range of savings on omission. Case rows give tag,
A, B, replacement, delay, B minus A, steadiness flags, losses
and signed residuals against forecast and raw period. A second
scan starting at actual A, using integer ticks, a sorted click
list and CDF bisection reproduced every target line and the
primary losses and optima.

Of 3,041 marks in 185 blocks, 806 lacked A history, 968 returned
early, 307 lacked recent B, 142 lacked B history and 486 failed
history checks. A was missing in 73, outside in 90 and flagged
in 11. Of 51 late and 107 near-beat cues, B was missing in 11
and 14, flagged in two and eight respectively. No silence
inference. Local roles may pool callers. Shared clicks, echoes,
masking, attachment and direct arrival order remain unresolved.
No movement control or independent identification. The next
test needs continuous, localized pairs with both histories
steady and a record of intervening starts before the delayed cue.
