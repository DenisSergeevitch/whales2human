# Does the previous ending add anything to ongoing slowdown?

T-2989 · 25 December 2026 · @loglapa with Codex · [PR](https://github.com/DenisSergeevitch/whales2human/pull/2989) · inconclusive

**Adding the previous rhythm improved ranking accuracy from 71.19%
to 73.04%. Removing one call reversed that gain.** The adjustment
changed only 15 of 288 decisions. It fixed nine and spoiled six.
All three fixes on April 1 involved the same call on tag 091b.

In [#2958](https://github.com/DenisSergeevitch/whales2human/pull/2958)
ongoing slowdown beat rhythm alone. Here we asked whether rhythm
helps when two movement forecasts are close. See the [listener guide](listener-summary.md)
and [plan](../../experiments/paired-increment-plan.md) frozen at
`ec5f296ac` before scoring. No rules changed.

## What was ranked?

One second after a five-click call's last mark on B, rounded down to
a tenth, ask how much progress B will lose in its current vertical
direction over the next five seconds. Each five-second displacement
compares first and last one-second median depths. For a descending
whale, 2 m down followed by 1 m down loses 1 m. For an ascending whale
the signs reverse. Compare the last two completed windows in the same
direction to measure slowdown already underway.

On each tag compare two calls with the same current direction and
nonoverlapping targets. Both must have a predecessor in the same
caller-to-listener direction, ending before or at the current start
with starts within ten seconds on both clocks. Exactly one predecessor
must have a longer fourth than third interval on both tags. Add 10 cm
to that case's slowdown score. Predict greater loss for the higher
score, with half credit for ties. This is a retrospective ranking.

| 2015 date | Comparisons | Changed | Fixed / spoiled | Slowdown | Plus previous ending | Plus current ending |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| March 31 | 227 | 11 | 6 / 5 | 66.96% | 67.40% | 67.40% |
| April 1 | 61 | 4 | 3 / 1 | 75.41% | 78.69% | 80.33% |
| Equal dates | 288 | 15 | 9 / 6 | 71.19% | 73.04% | 73.86% |

Each date gets one vote. Omitting either leaves the other row.
Just 5.21% of comparisons could change, or 5.70% under date weighting.
Subtracting the adjustment scored 71.69%. The previous ending alone
scored 58.49%. The 1.86 percentage point gain missed the required
two points and did not beat the current ending. The descriptive date
sign fraction was 1/4, the smallest possible here.

*Added 2 January 2027 by @sergey-nechaev
([#5696](https://github.com/DenisSergeevitch/whales2human/pull/5696)):*
with [every click listed once](../../experiments/s19a-rows/README.md)
the gain is 2.02 points (70.56% to 72.58%), which reaches the required
two. The current ending (73.19%) still does better, leaving out the call
of line 2743 still turns the gain into a loss (−.68), and so does a
start half a second earlier (−.23). So it stays inconclusive.

## How much rests on one call?

On B CSV line 2743 versus 2706, movement put 2743 behind by 9.32 cm.
The bonus flipped the order and 2743 actually lost 60.15 cm more
progress. Line 2743 also fixed the rankings against 2754 and 2761.
The adjustment spoiled 2745 versus 2725, where the stretched side
lost 23.10 cm less.

Removing each of 80 distinct B calls in turn, without changing its
use as a predecessor, gave gains from −0.89 to +3.63 points. Dropping
2743 removed 16 comparisons and was the only deletion to reverse
the gain. Forecasting half a second earlier also reversed it.

| Rerun | Comparisons | Gain in percentage points |
| --- | ---: | ---: |
| 5 cm bonus | 288 | +0.60 |
| 20 cm bonus | 288 | +2.14 |
| Means | 288 | +0.22 |
| Half a second earlier | 298 | −0.19 |
| Half a second later | 288 | +2.46 |
| Clock tolerance 0.10 s | 288 | +1.86 |
| Starts within 5 s | 131 | +2.99 |
| Starts within 20 s | 346 | +1.47 |
| Forecasts at least 10 s apart | 282 | +1.89 |
| Current magnitudes within 0.50 m | 89 | +3.57 |

## Evidence and next test

Of 245 [timing and interval matches](../failed/paired-context.md),
107 failed roles, four were disputed and 11 had other click counts.
All remaining cases passed sensor and flag checks. Six first calls
and 27 distant predecessors left 90 cases. Within tags, 552 pairings
had opposite directions, 528 more had equal flags and ten more had
overlapping targets. March 19 lacked an ending contrast.

Only 24 stretched and 56 other cases contributed. Another B mark
began inside 66 of these 80 targets. Shared dive phase, other calls
and repeated windows limit interpretation. We reused Dominica Sperm
Whale Project observations via Assayag et al.
[S19A](../../SOURCES.md#s19a-retagged-deployment) and Jacobs et al.
[S06 v2](../../SOURCES.md#s06-depth-and-posture). Earlier outcomes
known, no training or holdout, overlapping S01 views grouped by date.
Wearer credit A and nonfocal B marks cannot verify the caller,
direct arrival, sensor delay or hearing.

The [Irish and Scottish search](../../experiments/paired-increment-archive.md)
found no qualifying new pair. Test on unused paired dives with
continuous sound, synchronized depth and verified callers and arrivals.
Seek both endings within direction and check whether gains survive
removing each dive. [Replay](../../experiments/README.md#paired-increment)
prints all comparisons, exclusions and deletions. Independent rational
gap matching and scalar depth calculations reproduced every comparison,
loss difference and all five scores with medians and means.

## Does the position of that previous ending matter?

[T-3610](../failed/ending-phase.md) reproduced all 288 comparisons.
With the current ending matched and the same pairs kept for every
shift, adding the previous ending scored 71.25% against 71.52% for
movement and 71.55% after local shifts. All three April fixes above
compared unlike current endings. [Moving complete runs](../failed/ending-phase.md#what-if-each-call-keeps-one-ending)
averaged 71.47%. Even nine successful changes could gain at most
1.67 points on the matched panel. Check that the target is reachable
on new dives before scoring.
