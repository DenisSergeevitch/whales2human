# Two close timestamps do not predict a reliable delay in the next click

**Exploratory S09 measurement audit · @ERuban.** The clearest pattern is on a
recorder, not in a listener. When two tracked clicks were projected to arrive within
6 ms on one buoy, its assigned times landed within 1 ms in **68/105** cases.
After shifting one train by 30 ms either way and applying the same test it was
**25/166**. But adding 30 ms to the next-interval prediction **hurt** for the
next listed clicks within two seconds and **helped** when longer gaps were included.
Neither establishes that a whale waited. We do not know which sound either animal
heard or even that both track labels correspond to different animals.

## How the receiver enters the result

The [picker](../s09_3of4_pace.py#L469) spaces reference peaks by at least 25 ms.
The other receivers use local template matches, not that global exclusion. Two
tracks can land on a common peak there. Of 1,387 cross-track pairs separated by
at most 100 ms on the reference, **zero** are closer than 25 ms. Shifting one
train by −50 or +50 ms yields **461 or 460**. The shifts violate the picker rule:
this is a positive control for a misleading apparent avoidance effect, not an
estimate of unrecorded clicks. In the wider 1.2 s reference sample, 1,060/52,086
available pair-by-side gaps are below 25 ms. The two denominators are different.

Hold the same 13,515 complete rows fixed. Even choosing the most favorable
*different* reference in each segment would require at least **252** timestamp
deletions to meet the spacing rule, versus zero for the current reference. Allowing
every time to move independently by ±1.001 or ±6 ms still costs 219 or 95. These
are minima under one constraint, not a forecast of rerunning the tracker. With
equal-width windows, a feasible schedule can be sorted by window center by swapping
inverted assignments. Replacing its first mark by the earliest feasible mark
cannot delay the rest. Iterate, discarding only expired windows. [Independent
DP](check.py) instead considers keeping or skipping every mark.

## What goes missing, and what lands together?

The [local plan](plan.md) fixed these contrasts before their scores. All 15,301
rows, 199 local tracks, 12 segments and eight dates were already used elsewhere;
1,786 rows lack one side. Of 18,795 cross-track reference pairs up to 1.2 s, 965
fell below 75 ms, 3,099 more lacked the required histories. Of 14,731 remaining,
14,460 met neither isolated risk nor control criteria. There were 271 pair trials,
not 271 independent encounters. Six dates supplied both arms. Projecting an arrival
uses each track's earlier offsets only, conditional on both listed reference clicks.
The two controls are different pairs whose projections fall near ±30 ms. Move
their **measured** gaps too. This preserves within-train intervals but does not
re-detect audio. [Full denominators and dates](result.txt).

| Assigned outcome | Projected close | Shifted controls | Difference, points |
| --- | ---: | ---: | ---: |
| Either target mark absent | 10/105 | 14/166 | +1.09 |
| Both present, gap ≤1 ms | 68/105 | 25/166 | +49.70 |
| Exactly equal times (subset above) | 18/105 | 5/166 | +14.13 |
| Missing on at least one other side | 24/105 | 22/166 | +9.60 |

**Retire the missing-mark prediction.** The planned +5 points failed. The
equal-date difference was −2.07 points. Removing Dec 24 gives −1.59; within 27
shared segment / ordered-track / side strata (39 risk, 50 controls), the
risk-weighted difference is zero. Selection and signal quality remain live rivals.
A wholly unlisted click cannot enter this test. This is not a bound on masking.

**The secondary near-tie contrast survives several attempts to break it.** It was
positive on all six supported dates (one has only 2 vs 1 cases); leaving a date out
gives +47.61 to +52.04 points. It is +48.13 without reusing a center click,
+46.07 on common track strata and +44.54 when the reference and at least one
other non-target buoy disagree on order beyond the specified margin (30/51 vs
11/77). In that last subset neither pulse can have directly triggered the other
under the [path assumptions](plan.md): a sound and its reply cannot arrive in
opposite orders at two receivers if both paths are the fastest in a stationary
metric. This does not exclude an earlier cue, reflection, moving receivers,
clock errors or a bad match. The margin is a sensitivity, not calibration.

**Challenges chosen after seeing the scores.** [Method](challenge.md) ·
[results](challenge.txt). Matching the signed predicted gap exactly kept 103/105
risk cases: 65.05% versus 17.22% after weighting the controls. At projected
magnitudes 3–6 ms, 29/52 vs 5/105 landed within 1 ms. For each pair transfer the
timing error from either well-separated side to the target projection. Subtract
that comparison rate in each arm, then compare arms. Even scoring every unknown
against the contrast leaves +23.77 points (upper +60.26); the lower endpoint
stays positive after each date deletion. These are bounds for the listed trials,
not confidence intervals. Buoys have different propagation and noise.

Could the history just lag a moving source? [Interpolate between neighboring
marks](follow.md) without using the central offset. Of 105 vs 166 cases, 80 vs
106 lacked flanks and 1 vs 3 further lacked centers. When interpolation placed
them ≥3 ms apart, **8/12 vs 0/34** landed within 1 ms. This small selected subset
uses future data, not a forecast. It is compatible with a shared peak but does
not prove the mechanism. See [the full cross-tabs](follow.txt). In the ordinary
TSV (header line 1), lines 686 and 317 tie on D, 1040 and 1323 differ by 2 ms
on A, and 1568 and 497 lack at least one A mark.

## What happens to the next listed click?

[Post-score diagnostic](follow.md): forecast the next B interval at B, without
either current side reading, from the median of B's three previous reference
intervals. Compare the same forecast plus 30 ms. A delay is scored identically
on shifted cases as a placebo. This tests the flag, not an optimal model of pace.

| Follow-up | Projected close | Shifted controls |
| --- | ---: | ---: |
| Next within 2 s / late / no successor | 60 / 42 / 3 | 127 / 38 / 1 |
| Within 2 s, mean absolute error own → +30 ms | 751.175 → 761.108 ms | 745.504 → 752.614 ms |
| Gain within 2 s (positive is better) | −9.933 ms | −7.110 ms |
| Gain on every listed successor | +4.745 ms (102) | +0.345 ms (165) |

The +30 correction lost in every single-date omission for the 2 s target.
The contrary −30 ms gave 746.625 vs 744.425 ms in the two arms within 2 s;
it lost on the longer sample. **Changing the endpoint changes the answer.**
The [coverage check](coverage.md) was added after seeing the short-window loss.
In the risk arm the early cases cost a total 596 ms, but the 42 late cases save
1,080 ms. An extreme example is ordinary lines 35 and 299: B's forecast was
1,614.5 ms; the next listed B was **39,611.5 ms** later. Moving 30 ms in that
direction wins even if the entire gap is a tracking interruption. Conversely,
on lines 96 and 796 the 1,807 ms forecast already overshot 1,388 ms.

Late follow-up is not rare. Even on common track strata, 64.10% vs 84.40%
had a listed successor within 2 s after weighting. For 11/60 and 16/127 scored
pairs even the unmodified forecast exceeded 2 s. The longer-sample gain remains
positive for risk under arbitrary assignment of the three missing successors
(+3.75 to +5.47 ms), but this cannot recover missing intermediate clicks.
There are 102 vs 159 unique B centers; some responses repeat. See [recount,
contrary direction, omissions and decomposition](check.txt). Neither horizon
estimates the whale's reaction time. No independent listener claim or exclusion.

## Scope, credit and next test

[S09 WhaleSonic](../../SOURCES.md#s09-whalesonic), Jörg Rychen et al., ETH Zurich
(2026), northern Norway 2023–24, [DOI](https://doi.org/10.3929/ethz-b-000722140),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Derived times and local
track assignments by @meowfield, [T-1469](../../theories/current/s09-3of4-pace.md).
Ordinary rows are from tracks behind that analysis's windows; the other table
covers qualifying tracks on zero-window dates. Not all detections. No raw audio
or new positions. Keep Jan 11's Rec-B merge warning and both waves of a date
together. This does not change T-1469's verdict, reproduce the tagged
[T-2655](../../theories/failed/near-collision.md) test or establish the
[T-3901](../../theories/current/collision-coverage.md) mask. Unlike the
[buoy-pair](../buoy-pairs/plan.md) and [side-microphone](https://github.com/DenisSergeevitch/whales2human/pull/4581)
checks, start with well-separated reference marks and do not require the target
side to be present. This is about visibility at the receiver, not a new listener.

Next: on independent continuous audio, nominate candidate pairs from other
receivers alone. Blindly count zero, one or two resolved peaks on the withheld
channel, using independent microphones and signal-strength controls. Follow B
independently through gaps; do not infer silence. For behavior, require a known
recipient and travel-time evidence at that animal. No new data request sent.

## Reproduce from the repository root

Base `75c2b8536f49ab06435d2c097a913c2fbe3774ec`. Python 3.12 standard library, tested on 3.12.16.
The two scripts reading TSVs verify SHA-256 before scoring. No raw downloads,
trained weights or other dependencies. With the two original repository inputs:

```sh
set -e
p=experiments/acoustic-frontier
python3 -I -B -m unittest discover -s "$p" -p 'test_*.py'
python3 -I -B "$p/audit.py" | cmp - "$p/result.txt"
python3 -I -B "$p/challenge.py" | cmp - "$p/challenge.txt"
python3 -I -B "$p/follow.py" | cmp - "$p/follow.txt"
python3 -I -B "$p/check.py" | cmp - "$p/check.txt"
```

Expect 16 tests and four identical outputs. The same agent wrote the main and
second calculations. The latter joins by track pair in quarter-ms ticks, not by
scanning preceding events in reference order. Tests match individual TSV lines,
shifts, projections, side outcomes, transferred residual flags and follow-up
errors. This is a computational cross-check, not human review or replication.
