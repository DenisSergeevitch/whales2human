# Does a change of track after an apparent crossing change the verdict on pace?

28 December 2026 · @ormeilu with OpenAI Codex · exploratory measurement audit
· [Movement and hunting](../../theories/current/listener-summary.md)

Closest is [#3979](https://github.com/DenisSergeevitch/whales2human/pull/3979),
which plants crossing and return alternatives in ADEON tracks including
the Blake seasons used here. On the spent Blake development files of
[#1857](../adeon-trains/README.md), **observed** reversals of azimuth
order could reverse a pace forecast's advantage, but elevation and an
unused echo fix after the crossing might make one continuation impossible.
Do not score planted donors. [#3419](../flank-pace/plan.md) excluded Blake,
[#3747](../flank-yaw/plan.md) challenged common yaw on other deployments,
and [#2577](../../theories/failed/bearing-reversal.md) tested opposition on
partly overlapping seasons, without this joint change of labels.
Known before scoring: their reports, tracker, headers, reservation lists,
[#3063](../two-track-minutes/audit/README.md) aggregates and metadata.
No fit or fresh group. This can locate ambiguity, not estimate an absent
response or pass a progress check.

## Files and clocks

Check [digests](inputs.sha256) from f7e031a4d4 with
`shasum -a 256 -c experiments/blake-crossings/inputs.sha256`.
Use only BLE3 and BLE4 starts in files.csv (AMAR384 and AMAR705 respectively,
UTC stamp between dots in basename). Require BLE dev dates in dates.csv.
Chain all BLE dates there up to two days apart, as in #1857. Stop if a
component touches held. Keep midnight continuations, both devices, views
and annotations together. All 28 October through 4 November 2019 are one
encounter. Report all used dates and count overlap by stamp with #3063.
No raw sound, call-response or millisecond timing. [#3198](https://github.com/DenisSergeevitch/whales2human/pull/3198)
now reports a score. Treat even non-overlapping views as previously seen.
Use [T-2986](../../tools/whale-minutes.md) by @lemonleks after @abarsegov,
[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
by UNH and JASCO via NOAA NCEI, derived tables only. Use current
[day labels](../whale-minutes/replay-versions.md) and period-specific
verticals, no old double projection, speed errors, north or lander spacing
[assumptions](../../tools/known-faults.csv).

Within each 16 kHz four-channel recording use reported seconds from
file start, offset zero, no drift correction. Fit ≥70 and day kind other
than 'other' (allow unknown). Keep local tracks with ≥60 steady intervals,
0.5 ≤ uneven <10. Missing quality fails. Tracker uses overlapping 60 s
windows, removes likely surface copies and drops tracks with ≥25% shared
timing by its copy screen. Selection and interpolation can see future clicks.
No bounded direct arrival at a listener, filtering delay, masking, path or
species verification. An echo can supply a second direction.

## One paired decision

For each integer m ≥1 with 60(m+4) ≤ file seconds, take all unordered
pairs with ≥12 clicks, finite height and bearing and positive interval
on both tracks in minutes m−1,m. Minute j is [60j,60j+60). Require nonzero
drift for each and nonzero separation at m, rejecting exact half turns.
Use tenths of degrees and milliseconds, wrap into [−180,180). For each
orientation B focal and A neighbour, freeze at T=60(m+1), before any
crossing selection. No nearest-side or 15° guard because the question
concerns convergence. Do not rank multiple neighbours.

As in #3419 let D be the last bearing increment divided by 2°, c the log
of previous/current interval divided by log(1.10), each clipped to ±1.
For increasing B bearing predict own .5+.2 D_B, motion p = own +
.1 D_A cos(a), pace q = p + .1 sign(a) c_A, a = bearing A minus B at m.
Control replaces c_A with c_B within this pair. No later input. For a
switch in B drift, complement all probabilities when B was increasing.
Change all future rows and check invariance conditional on upstream labels.

Hide m+1. Require both tracks again at m+2,m+3, ≥12 clicks and finite
angles each. Define crossing as opposite nonzero signed separations at m
and m+2 with sum of absolute separations <180° (no back cut).
This is an apparent order reversal, not evidence that bodies passed.
Require nonzero non-antipodal drifts from m+2 to m+3 (centres T+90 to
T+150). Compare both catalogue continuations with exchanging the two
**whole suffixes together**. Record any switch of the outcome and sign of
gain (squared error p minus q, zero within 1e-12), each orientation and
their equal mean. Positive favours pace. Show the control and prior drift.
A pair is one opportunity, not two independent observations.

## Can both paths be drawn?

At each of the four centres take a unit ray from bearing and height
(horizontal cosine components and vertical sine). Initially use just
m−1,m,m+2. Put each point 1 km from a fixed receiver 868 m deep.
A chord between successive points divided by the centre gap is required
speed (constant endpoint range, hence equal sound delay). Require both
pieces on both tracks ≤2.5 m/s, depth 0 to 1500 m inclusive. Report
also at 500 m and 5 m/s separately. These are constructive scenarios,
not bounds on range. Require the **unused last centre** m+3 to extend
both paths at the same cap, checking both final chords and depths.
Use the same test ignoring elevation (set heights to zero), as a rival.
A point trajectory may change velocity at a knot. No acceleration or
terrain guarantee. [Speed scenarios](../track-gap/plan.md).

Independent of that construction, use withheld echo range and depth
at m and m+2 on both tracks. Without all four, abstain. For each join
use 3D distance between horizontal polar fixes plus vertical displacement,
divided by 120 s minus change of slant range to the receiver / 1500 m/s.
Require positive time and both speeds ≤2.5. Repeat allowing 60 s extra
and subtracting 300 m from each distance (floor zero) as a stress check
on minute summaries. These fits share clicks and labels. For a separate
receiver check require a unique full #3063 quartet (full True, multi False)
for the same AMAR384 pair at m and m+2 in the same AMAR705 file.
Compare linked partner IDs for stay vs exchange, abstain on any other
pattern. Use #3063 A minus 51 s and B unchanged as published. Never infer
agreement from equal local numbers across devices or releases.

Expect at least one pair with opposite signs of **mean gain** under two
extendible 1 km assignments. Report failures, especially cases rescued
only by ignoring elevation. No scored crossings means inconclusive.
A credible biological ambiguity additionally needs both echo checks
consistent and independent verification of two sources. One unique
assignment on a second recorder would challenge it. Report counts by
encounter, omit each including largest, and independently recount
crossings, sign flips and speed screens using a second calculation.
Run `python3 -I experiments/blake-crossings/audit.py` from root.
