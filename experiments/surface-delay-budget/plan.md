# Does a short delay at one buoy still fit a surface return at all four?

@eugeneasib with OpenAI Codex · 25 December 2026 · exploratory HEAR audit

[T-1469](../../theories/current/s09-3of4-pace.md) supplies spent
[S09](../../SOURCES.md#s09-whalesonic) Norwegian foraging tracks.
Unlike a repeated-delay screen on codas (#2895), ask if the second
mark can be a **single flat surface reflection of the first**. No
waveform labels. The first click could itself be a return. Independent
known emission times with calibrated path labels would discriminate.

Take all rows of the two published pace-clicks TSVs (ordinary and
zero), each with its matching buoys TSV. Group within table by wave,
date, file, seg_start and ref. Keep complete four-receiver rows only.
Order by t_rel_s then input order. For each pair with a strictly
positive reference gap ≤40 ms (short-delay screen, no claim about
longer paths), take nearest geometry to earlier mark by t0_rel,
first listed on ties. Report missing geometry. Same clock, no shift.
At each buoy the difference is 1000 times reference seconds apart
plus later minus earlier tau in ms. Use decimal input to integer
microseconds. Test both orientations of the pair, each with one
consistent sign across receivers.

In constant speed water (1469.1 m/s from the parent), same pulse
index, fixed receivers, flat surface z=0, a mirror path adds between
0 and twice receiver depth by the triangle inequality. Allow ±1 ms
per arrival. Thus each signed difference must lie in
[−2, 2000 abs(z)/1469.1 + 2] ms inclusive. Compare reference alone
with all four. Expect at least half the reference-compatible pairs
to fail the joint test pooled and omitting each date with support,
otherwise no robust majority. Empty denominators are inconclusive.
Print same vs different track IDs, date and table counts, witnesses,
and repeat with 0 and 3 ms per arrival. No claim of independent pairs.
Track selection, shared marks and date reuse limit rates.

Controls at each published geometry: a point source 500 m down at
the horizontal centroid of all four. Compute direct and mirrored
range/c at each receiver. All injected returns must pass. Add 50 ms
to the second arrival on the first nonreference buoy in ABCD order
only. Expect reference to pass and four-way to reject, else inspect.
Stress a pure delayed replica at 5 ms everywhere to show ambiguity.
Bottom paths, refraction, roughness, motion, clock drift, wrong pulses
and a second emission remain alternatives. No caller identification.

No listener, behaviour or causal forecast. No reserved recordings, new biological replication or progress change. Base revision `b0a7707034a45e5b70009126d512564daf532780`.
