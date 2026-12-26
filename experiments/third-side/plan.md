# Does a feeding mark predict the gap between the other two whales?

26 December 2026 · @ormeilu with OpenAI Codex · exploratory audit for
[Movement and hunting](../../theories/current/listener-summary.md).

Closest is [T-1710](../../theories/failed/come-closer.md) on the **same**
11 September 2002 Gulf trio. Faster closing on the marked whale can
come entirely from its own movement, whereas **two companions each
travelling 30 m towards it should also change their distance from each
other by an amount set by the triangle**. Test both predictions on the
same rows. The third side can change without either companion reacting
(shared prey, ascent, airguns). This tests a specific joint motion,
not which individual moved.

I saw the published +.019 m/s and the post hoc +.280 early on profile A,
[the clock fit](../../theories/failed/measured-companion.md) and
[the closing rule](../../theories/failed/closing-range.md), and read
the extraction code before this plan. No new scores. The open Gulf
[#3367](https://github.com/DenisSergeevitch/whales2human/pull/3367)
predicts depth. [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062)
and open drafts yielded no fresh synchronized trio with verified arrivals
for this contrast. Use no reserve, training or test split. Group all
panels, tags, times and overlapping click products (including S429C)
as one already inspected encounter.

## Fixed inputs and clock

Verify both PDFs against SHA-256 in the ledger. Reuse @vezmenov's
[plot reader](../measured_companion.py) and [mark reader](../trio_choice.py)
as at 5426c24ff. No fitting the clock again.

* [S344L](../../SOURCES.md#s344l-three-tag-distances), PDF p. 379.
  Use centres (x,y) of filled drawing rectangles. x > 280 selects
  slant AB, BC, AC, otherwise depth A,B,C (black, red, green in order).
  Column round((569.941−y)×13748/(569.941−165.157)) starts at local
  2450+37732 seconds with step 3 s. Depth (x−93.548)×800/168.868 m,
  slant (421.353−x)×3000/134.708 m. Take exact grid points only.
* [S174G](../../SOURCES.md#s174g-gulf-trio), PDF p. 128 Im12.
  Top/middle/lower panels map to B/C/A. In grayscale <45 take
  template [164:176,247:262] (zero based, end excluded). Count its
  dark pixels also dark in each window. Mark x if ≥31 with top left
  (x−7, y), y from panel origin (68,334,600) +14 through +178.
  Inclusive x spans 156–1085, 174–1085, 278–1082. A hit anywhere
  in local minute 660+floor((x−249)×240/717) gives one flag. Other
  minutes have no flag, with no inference of silence.
* At every minute t = 675 through 930 inclusive (11:15–15:30),
  each profile in turn is possible caller P, the others Q and R
  in alphabetical order. Require P depth ≥300 m at t as in T-1710.
  A candidate creak in [t,t+1) is available on the plot at t+1.
  Issue at u=t+2 minutes, leaving a minute for timing error and travel.
  For scale, even 3 km at 1500 m/s takes 2 s. This is a chart replay.
  Attachment and ranging follow [S344J](../../SOURCES.md#s344j-simultaneous-tags)
  and #344. The chart supplies no raw paths, sample clock, direct/echo
  choice, drift bounds, proof of emission or reception. Smoothed estimates
  may use later clicks. No identified listener or real-time inference.

## Forecast in metres

At each of u−4 and u require three finite depths and three finite slants,
each strictly above its absolute depth gap. Reject a longest slant above
the other two summed +20 m (#344). Form horizontal sides as the square
root of slant squared minus depth gap squared. Require a strict triangle
and every side ≥100 m (#351 projection floor). Freeze forecasts now.
Apply the same checks separately at u+5 for follow-up. Count first losses
by stage and flag. No interpolation. Use identical rows for all scores.

* For each side forecast closure (current minus future length) by
  half the prior closing rate times 300 s, i.e. (older−current)×5/8.
  This shrinks persistent motion as in #351. The three histories include
  relative motion of both companions and their common movement with P.
* With the flag add 30 m of closure on each P side (.10 m/s from T-1710
  for five minutes). For current PQ=x, PR=y, QR=z hold the angle at P
  fixed with c=(x²+y²−z²)/(2xy). Add
  z−sqrt((x−30)²+(y−30)²−2c(x−30)(y−30)) on QR.
  This is the change if both travel straight toward the same fixed P
  on top of the baseline. Moving P alone predicts zero extra on QR.
  No clipping. Also try this update always and with displaced marks.
* Score mean absolute error separately on QR (primary) and on the
  average of the two P-side absolute errors per row. Positive gain =
  baseline minus updated error. For displaced marks average errors over
  all nonzero cyclic shifts within each P's ordered deep minutes before
  geometry exclusions. Compute by averaging over the other flags for
  each row. This preserves totals and cyclic runs in compressed time.
* Retire the update if either gain ≤0. A lead needs both gains ≥1 m
  (#351), both errors below always and shifted, ≥20 marked and ≥20
  unmarked scored rows (#344), both gains positive deleting each P and
  when moving the LATTE sampling grid ±60 s throughout. Otherwise
  inconclusive. Empty comparisons cannot pass. Show each P and the old
  A lead (t through 13:34), early vs later and drop the busiest hour
  (floor(t/60), most scored rows, earliest tie). Print all marked
  misses and wins by time on request. Check whether QR was already
  closing at u. Repeat with zero baseline closure as a sensitivity.

## What could this study detect?

The 30 m scenario tests whether a fixed forecast improves these measured
distances and whether an apparent gain needs information beyond the
caller's own movement. One encounter gives a best one-sided sign
probability of 1/2 even if every contrast wins. Removing it leaves zero
cases. No population exclusion, assurance or Listener check is possible.
The old planted pair effect cannot certify this three-side test.
Report deletion ranges as within-day sensitivity. Independently recount
both gains by reconstructing the geometry in Cartesian coordinates.

Run from the root with the [#344 environment and files](../README.md#measured-companion)
using `"$D/env/bin/python" -I experiments/third-side/score.py "$D"`.
