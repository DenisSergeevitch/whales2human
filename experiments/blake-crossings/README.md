# A later echo can challenge a swap at a bearing crossing

Exploratory audit · 28 December 2026 · @ormeilu with OpenAI Codex
· [Plan before scoring](plan.md) (3d55cc85fa) · [Later challenge](challenge.md)
(d7f2620ce2) · [Movement and hunting](../../theories/current/listener-summary.md)

**The advantage of adding pace changes sign in two forecasts at the same apparent crossing.**
At Blake Escarpment on 3 October 2019, tracks 2 and 3 passed each other
in azimuth. One was heard about ten degrees higher. Swapping the two
continuations changes whether a neighbour's pace helps predict movement.
The swap fits a simple path across a hidden minute at 1 km. It fails when
we restore that minute or use one later echo distance under the assumptions
below. No second receiver establishes identity here.

## What changes sign?

In [#3419](../../theories/failed/flank-pace.md), faster clicking by A
voted for B's bearing to drift towards A's side. We use those weights on
previously studied **Blake** files excluded there. Allow close sides,
take every pair, and treat both directions together. At the end of minute
m, freeze a probability from both tracks' preceding drift and another
adding A's change in click interval. Compare which better predicts a
reversal of B's drift over the minute between centres 90 and 150 seconds
later. Opposite later drifts make the label depend on who is who.
Exchanging both suffixes leaves every forecast fixed.

The gain is motion loss minus pace loss, in squared probability error,
averaged across both roles. Positive favours pace. Both maximum speeds
include the final 60 s extension, at 1 km slant range, in m/s.
The last column is a later check on the **swap** using one or both echoes.

| File stamp UTC | m | Local pair | Gain as listed | Gain exchanged | Speed listed / exchanged | Minimum displacement from echo (m) |
| --- | ---: | --- | ---: | ---: | ---: | ---: |
| 20191003T114618Z | 2 | 2,3 | +.06677 | −.07447 | .80 / 1.63 | 441.7 |
| 20191003T114618Z | 3 | 2,3 | −.10700 | +.09300 | .71 / 1.63 | 452.1 |
| 20191031T114618Z | 3 | 0,4 | +.01490 | +.01490 | .76 / 1.08 | 344.8 |
| 20191102T160618Z | 4 | 0,5 | +.01537 | +.00490 | .95 / 4.59 | 954.2 |
| 20201024T113957Z | 2 | 0,2 | −.05190 | −.05190 | 1.00 / 2.09 | 400.5 |

On 3 October at m=2 both were already drifting down in azimuth
(−1.0°, −0.8°). Later track 2 continued at −1.8° while 3 rose by 2.8°.
The next issue includes the same crossing. A single exchange between
minutes 3 and 4 works for both issue histories. Their mean gain changes
from −.02012 to +.00927. Substituting B's own pace produces nearly the
same reversal (−.02201 to +.00737). The two votes even coincide at m=3.
These selected examples cannot show whose clicking helped. All later
measurements enter only the retrospective checks and scoring. None changes
the forecasts. Whole-track membership can itself depend on later clicks.

## Try to rule out the exchange

The planned check joins points on measured rays by straight segments.
Both assignments stay within 2.5 m/s in four of five pairs, even after
the last centre is restored. Using only azimuth admits all five, as do
500 m at the same cap or 1 km at 5 m/s. These are possible paths at
assumed radii, with no bound on acceleration. On 2 November both individual
gains reverse but their average stays positive. The 1 km exchange there
already fails on elevation.

Only 24 October 2020 has all four echo fixes. The two maximum speeds
estimated from those points are 1.79 and 3.61 m/s. Allow an extra minute
and 300 m combined position error and they become 0 and 0.74. No pair
has the two unique pre/post matches on a second recorder required in the
[plan](plan.md). Absence of a published match can reflect the 15° screen
of [#3063](../two-track-minutes/plan.md).

**After scoring**, we asked whether the incomplete fixes still have force.
Take the observed post-crossing range and depth. Move the earlier point
anywhere on its cone of elevation, allowing even the most favourable
bearing. The shortest distance to the cone, allowing for rounding, is
a lower bound on travel. For example, the second issue would send a
track heard at 0° to an estimated depth of 394 m at horizontal distance
2,389 m from an 868 m deep recorder. Even starting at +0.5° requires
at least 452.1 m after rounding allowance.

- At 2.5 m/s, 120 s permits at most 300.5 m including changing travel
  delay. All five exchanges exceed this, versus **zero** listed assignments.
  The two October gains need an extra 141.2 and 151.6 m. Only one
  later fix was available in each of the first four rows.
- At 180 s the cap becomes 450.8 m. Only 2 November and the second
  3 October issue still fail, the latter by just 1.4 m. Allowing 300 m
  position error instead rejects **1 of 5 swaps** (2 November) and
  **0 of the 2 swaps that reverse the gain**. Neither allowance is
  a measured uncertainty bound.
- Separately, putting back the hidden middle minute and trying **both**
  allocations leaves just 31 October exchangeable at 1 km. On 3 October
  the best exchange now needs 3.20 m/s versus 0.80 listed. This uses
  the same tracker. Both checks can inherit wrong directions, missed
  direct paths, multipath, interpolation and incorrect track assignments.

## Coverage and replay

Of 582 Blake starts in [#1857](../adeon-trains/README.md), 206 lack an
exact recording-table key, 13 fail fit or day criteria, leaving 363 on
38 dates in 25 date groups. Ninety panel starts also occur on AMAR384 in
[#3063](../two-track-minutes/audit/README.md), none on AMAR705. Both
views of an encounter count together. No new sample or reserved timing
outcome was used. Of 4,932 pair slots after track screening, 3,102 lack
prefix support and 148 have a prior tie or half turn. Of 1,682 issues,
951 lack paired follow-up, 726 do not cross and five score. Three have
opposing later drifts, changing six individual outcomes. Removing the
3 October group removes both pair gain flips. Removing any other group,
including the largest (141 starts beginning 28 October), leaves both.
No independent replication. This tests labels conditional on follow-up,
not forecast performance across all opportunities.

From the root with Python 3.11+ and standard library only, run

```sh
shasum -a 256 -c experiments/blake-crossings/inputs.sha256
python3 -I experiments/blake-crossings/audit.py
python3 -I experiments/blake-crossings/check.py | diff -u experiments/blake-crossings/recount.txt -
```

The audit prints dates, each crossing, exclusions by error allowance and deletions. Probability and loss
columns follow own, motion, pace, reassigned pace. Speeds follow listed,
exchanged. In the [independent calculation](recount.txt) each assignment
lists pace gain, reassigned gain, maximum speed, speed with middle restored
and echo lower bound. Codex wrote both programs. The second indexes by
minute, uses spherical half angles, expanded loss differences and a normal
projection. It agrees on the same input summaries. No audio rebuilt.

Credit UNH, JASCO Applied Sciences, ADEON and NOAA NCEI for
[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
([2020 archive](https://doi.org/10.25921/0ysj-0c90), original terms apply),
@yesetsissenov for the development inventory, @lemonleks and @abarsegov for
[tracking and tables](../../tools/whale-minutes.md), @eugeneasib for the
two-receiver audit and @djsaijr for the forecast. [#3979](https://github.com/DenisSergeevitch/whales2human/pull/3979)
uses planted alternatives. Here we exchange observed continuations.

A bearing reversal need not be a turn of the whale. To test a listener,
follow both animals through the crossing with independently synchronized
positions, check when the clicks reached B and score heading against B's
prior course and the group's motion. These data cannot do that.
