# Do two deep click trains thin out in succession?

2026-12-20 UTC · @vezmenov · [T02](../theories/current/shared-rhythm.md).
Related to [array pace](../theories/current/array-pace.md),
[#285](https://github.com/DenisSergeevitch/whales2human/pull/285)
and [#397](https://github.com/DenisSergeevitch/whales2human/pull/397).
A new observation in a different ocean. Test a decrease in plotted
click counts on separated deep paths rather than absolute rhythm
classes at a station.

## What I know

Brian S. Miller's [Otago thesis](https://hdl.handle.net/10523/2173)
(2010), Figure 4.5, 30 Oct 2007, Kaikoura. The author describes
three audible whales at times, noise from a passing boat at about
00:37–00:41 UTC and a diffuse reflected track above the array.
Table A.1 appears to put this time in recording 12 (two whales).
Chapter 4 describes a ±15 s filter. I inspected the text, PDF
drawing types, tick geometry, the first three vertical marks,
one multipath mark and marker counts. I have not plotted tracks
or compared their timing. There are 6,846 vertical strokes of the
right size, each plausibly one bearing. The horizontal resolution
looks near half a second. Treat this as one exploratory encounter
with retrospective signal processing. No training on other splits
of it. The repository has an additional movie with a May 2008
timestamp. It is not the recording tested here.

## Forecast

Every 20 s from 00:23 to 01:06 UTC, use the two windows
[t−60,t−40) and [t−40,t−20). Stop at t−20 to guard the outlier
filter. Predict how many marks remain on a second deep bearing
in [t,t+20) within a fixed angular window. A donor path losing
clicks could presage a drop on the recipient path. Neither
hearing nor any behavior during gaps is observed. Directivity,
turns, receiver motion and shared noise can reduce both counts.
A missing mark means no plotted detection at this bearing.

Use only arrivals below −5° in the lower panel. On each history
window, find the integer center from −85 to −6 degrees with the
most marks within 4° (ties closest to the window median of the
marks inside that band, then more negative center). Replace
center by the band median. Repeat after suppressing points
within 8° of that median until no cluster has six marks.
Accept pairs with ≥15° separation in both windows and mutual
unique matches within 5° over the two windows. Count within
4° of each respective median. Require at least six in both
windows on both paths. If several pairs qualify use the pair
maximizing the weakest count, ties by summed count then lower
angles. Use both directions, one forecast per recipient and
issue. Recount the future window in the **fixed recent** band
without any relabeling using future points. No forecast if the
chart is truncated at a window, or the histories are ambiguous.

Define fractional loss as (old − recent)/old clipped to [0,1].
Own forecast is max(0, recent + .5 × (recent − old)). Shared
multiplies Own by the recent/old ratio for all lower-panel marks
outside both current and old track bands, smoothed with 10 in
both numerator and denominator, clipped to [.75,1.25].
Multiply Shared by 1 − .5 × donor loss. Score absolute count
error per 20 s, lower better. Compare with persistence, Own,
Shared, opposite adjustment and applying the same loss rule
to the recipient. Report warned and all, both directions, early
and late halves (00:45 split), excluding histories or outcomes
touching the reported boat interval, and ignoring issues
where B was already thinning. Rotate donor losses through
the ordered eligible times together for both directions.
Inspect 3° and 5° bands and a one-second grid displacement.
Report time rounding, suspected echoes, individual misses and
raw retention counts. Check for corresponding positive angles
and for surface delay support in the upper panel. Do not equate
angle alone with whale identity.

A lead requires ≥20 paired times, ≥10 warned issues in each
direction, ≥.5 mark saved over Shared, beating Own and persistence,
positive gain in both halves, both directions and without the boat,
and beating 95% of rotations. Retire on adequate support with
no gain. Otherwise inconclusive. Require a second date and
independent path confirmation before a biological claim.
Read the vector plot twice independently, check distinct strokes,
axis calibration and trial counts. Keep raw material external.

## Reading details before scoring

The PDF also has 13,692 short diagonal strokes. Check whether
these draw crosses centered on the same 6,846 plus signs before
using any mark count. If separate sets are present, keep the plus
signs primary and report the discrepancy. Measure from the first
and last plotted clock ticks at x=208.808 and 439.496 points
and y=513.171 for zero, 458.675 and 567.604 for ±50°. Use
the nearest .001 pt displayed stroke centers, without snapping
times further. Endpoints of the plot appear to span the full
planned grid. Include only windows with 15 s inside each edge.

Require each path to have one and only one partner within 5°
in the other window in both directions. Count the complement
for Shared on all signs, including possible surface echoes,
outside all four bands. Mirror the center across zero for the
positive-angle diagnostic (±10°). For a parallel ray at receiver
depth 100 m and sound speed 1500 m/s the surface delay in ms is
approximately 133.33 × sin(|angle|). Count same-window groups
of black upper markers within 12 ms of this prediction against
a shift of 300 s in either direction when both controls fit.
This is a geometry check. Depth, spread, refraction, proximity
and repeated angles can defeat it. Give one sensitivity requiring
≥3 such marks for each recent bearing. Count one upper symbol
per diamond and inspect legend positions. Use the same grid
with issue times plus one second, and rerun the full matching
with 3 and 5° widths retaining 8° suppression. For an empty
donor-loss subset, report no estimate.

## First outcome and stricter reading

The first implementation (dc74776) requires depth angle <−5°
for finding clusters but counts marks in the entire ±4° band.
Two times (00:45:40 and 00:46:00) qualified. Shared 14.40625
versus adjusted 13.20415. Persistence 13, one warning each way,
opposite signs. The shallow centers were barely below −5°.
The instruction to use only arrivals below −5° should extend
to counts too. Apply this reading as primary, including the
outcome. Keep all marks outside the bands in the shared control
as explicitly planned. Preserve the full-band results. Do not
adjust the cutoffs. The whole history for a given issue ends
20 s earlier. Check for thinning already present during this
gap descriptively, without using it in any forecast. Audit
coincident deep/shallow arrivals, ±0.5 s timing, mirror
ambiguity and count each exactly repeated marker center once
as a sensitivity. Explain why counts in each interpretation
may move even for a continually clicking animal.

## After both counts

The strict reading gives 13.25 → 11.22125 against persistence
11. In both warned cases the recipient count has already fallen
in the intervening 20 s. No rule changes. An additional
attribution check uses Miller Figure 4.7. Its time-delay
series are for the target whale on the same date, and I have
seen the symbol counts, axes and legend. For each of its six
series compare times of deep and shallow marks at 00:44:40
to 00:46:20 with a generous ±0.5 s tolerance for the two
plots' rounding and shifts ±10, ±20 and ±30 s. Use maximum
one-to-one matches. Look for an excess in one direction only.
Compare to surface-delay evidence. This may fail because
subsecond matching of frequent clicks saturates. Also inspect
raw overlap with the guarded histories and whether the same
two bands remain in a one-second offset. It cannot change
the forecast or establish which click either whale received.
