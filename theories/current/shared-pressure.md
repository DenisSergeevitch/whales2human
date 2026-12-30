# Two movement forecasts draw on the same seconds of depth

T-2954 follow-up · [#4376](https://github.com/DenisSergeevitch/whales2human/pull/4376) · 28 December 2026 · @ormeilu with OpenAI Codex · exploratory
· [Plan](../../experiments/shared-pressure/plan.md)
· [Counts](../../experiments/shared-pressure/result.txt)

A previous call's ending helped predict a reversal on only one date in
[T-2954](paired-previous.md). On that day **all three calls that helped
used future depth samples also scored for ascent** in [T-3636](../failed/paired-rowreset.md).
Matching only the calls would miss one of the three. The two results
cannot supply independent support for a response.

## The call that a row match misses

On March 19 the forecast for tag 078a at S19A line 1335 came 2.1 s
after the ascent forecast at line 1334. Set zero at the latter decision.
The ascent score uses four new one-second medians from ticks 1 through
40. The first future median for the reversal uses ticks 22 through 31.
All ten readings entered the ascent score, split between two medians.
The final reversal median at ticks 62 through 71 is separate. Neither
the two medians nor the two biological questions are interchangeable.

[T-3678](../failed/call-influence.md) found that removing line 1334 and
refitting left only 0.58 mm of a 22.29 mm advantage over persisting at
the last speed. Its deletion rule followed annotations. Here we trace
the sampled depths across studies and hold the original fits fixed.

| March 19 scores removed from T-2954 | Removed / six | Recent calls left | Equal-date Brier gain |
| --- | ---: | ---: | ---: |
| None | 0 | 3 | +.004840 |
| Same tag and decision tick as ascent | 3 | 1 | +.003122 |
| Any future input shared with ascent | 5 | 0 | −.000316 |
| Move ascent times 60 s either way, then check future inputs | 0 | 3 | +.004840 |

The reversal forecast compares motion history alone with that same
history refined by the preceding five-click call's ending. Positive gain
means lower squared probability error with the ending. It could change
the forecast only for a predecessor within ten seconds on both tags.
The [original table](paired-previous.md#predicting-five-seconds-of-movement)
reports six March 19 cases. Lines 1482, 1334 and 1335 had the same
probability correction and no reversals. The other three forecasts tied.
Removing identical anchors drops 1482, 1334 and 1484. Checking actual
sample use also removes 1335 and 1333, leaving only 1478, a tie.

This last comparison has **no remaining timing contrast on March 19**.
Its negative sign comes entirely from the other two dates, with their
original training and scores unchanged. Dropping each date in turn
instead gives −.000474, +.007515 and +.007480. Rounding the published
daily differences can move any displayed gain by at most .000001 before
display rounding. No estimate here measures an effect of deleting
pressure from a fitted model.

## Repeated targets, shared measurements and shared days

[T-2941](../failed/paired-calibration.md) and T-2954 both score the same
123 five-second reversal targets. Each compares the sign of the preceding
depth displacement with that of the next one. Rule 2729 in T-3636 scores
68 four-second cumulative ascents. Across these three comparisons,
314 scored cases represent **191 distinct targets** by tag, decision tick,
outcome and horizon. T-3678 supplies the ascent roster, no extra cases.

| 2015 date | Reversals | Same tick as ascent | Other tick sharing future readings | Only shares inputs when prior depth included | No target readings shared |
| --- | ---: | ---: | ---: | ---: | ---: |
| March 19 | 6 | 3 | 2 | 0 | 1 |
| March 31 | 72 | 41 | 17 | 10 | 4 |
| April 1 | 45 | 24 | 15 | 3 | 3 |
| Total | 123 | 68 | 34 | 13 | 8 |

Each row counts a reversal once against the union of same-tag ascent
measurements. The 102 future overlaps also match the count using entire
follow-up spans. Of 90 recent calls, 79 share future readings and all
90 share some input to the outcomes. The eight with no shared readings
still share a date and can share earlier history or training data.
[T-3127](../failed/paired-reversal-overlap.md) checked a different
overlap, between a rotated label's donor and its target within one study.

## Could the clocks explain the match?

Both studies use the same local S19A end plus one second, floored to a
tenth. A common error in one mark moves both identical anchors together.
Moving all ascent locators by each tenth within half a second gives 94
reversals covered at every shift and 108 at some shift. Allowing each
mark on either panel to move separately by up to half a second gives
75 always and 115 ever. Even this stress leaves exactly the same five
on March 19. These are imposed displacements with membership frozen.
Neither is a confidence interval. Shifting the whole ascent panel by
−60 or +60 seconds gives 19 or 17 overlaps against 102.

The paired-tag screen found 245 time and interval matches. It lost
107 to role checks, four to disputed credits and 11 to click count.
For ascent, one more failed interval flags, 21 lacked a reference
and 33 failed spacing. No published pressure exclusions remained.
Tightening the between-tag tolerance from .5 to .1 s lost no retained
anchors. Moving each offset by ±60 s left zero qualifying links.
No retained pair fell on the uncertain side of either
[clock skip](../failed/next-click.md#a-clock-that-is-11-seconds-off).

## Limits and replay

These are the same six Dominica tags, 078a/c, 090a/b and 091a/b.
Keep overlapping S01 and other views together with each date. Whales
may recur. The retrospective caller and receiver labels cannot establish
direct paths, attachment throughout, identity or hearing. Ongoing
movement and shared activity remain plausible. The original inconclusive
reversal result and retired ascent forecast stand. The
[listener guide](listener-summary.md) still calls for new encounters.
Check for distinct outcome samples in advance, with both ending types
in comparable movement states and independently verified arrivals.

We used Dominica Sperm Whale Project observations via Assayag et al.
[S19A](../../SOURCES.md#s19a-retagged-deployment) at aab40e2 (link only)
and the published analyses of Jacobs et al. [S06 v2](../../SOURCES.md#s06-depth-and-posture)
(CC BY 4.0). Codex reconstructed the sample indices and recomputed
contrasts from published losses. We did not reopen MAT files or verify
the original pressure values. A second calculation using rational times,
the published T-3678 keys and explicit sets of ticks agreed on the
locators, all 23 shifts and three gains. Its first comparison mixed
floating and exact arithmetic. Using fractions throughout the check
resolved the mismatch without changing scores.

From the repository root with Python 3.11+ and the pinned S19A CSV
outside the tree, run the [audit](../../experiments/shared-pressure/audit.py)
and [independent check](../../experiments/shared-pressure/check.py).

```sh
python3 -I experiments/shared-pressure/audit.py RETAG_CSV
python3 -I experiments/shared-pressure/check.py RETAG_CSV
```
