# Does the vertical gap fit an apparent caller switch?

@TeaOwl, exploratory. I know [T-297](../theories/current/pair-range.md),
[#395](https://github.com/DenisSergeevitch/whales2human/pull/395) and
[#606](https://github.com/DenisSergeevitch/whales2human/pull/606).
Unlike [#638](https://github.com/DenisSergeevitch/whales2human/pull/638)
this uses two codas and pressure at each arrival, with no smooth-trajectory
assumption. All dates spent. A single source with inconsistent credits
or a non-direct arrival could mimic a reply. Close tags and displaced
sound sources could also explain small delay changes.

Use T-297 directed links in tag order (S01 roles, S19A date join,
S06 v2). Pair consecutive retained links with positive start gaps
at most eight seconds on both clocks, same REC within each tag and
opposite wearer credits. Do not require complete calling coverage.
Check finite pre-release depths at each first click, flooring on the
10 Hz grid. Count every exclusion. This is an offline prerequisite
for treating the next linked coda as B's action, not a live forecast.

For A then B let D be wait on A minus wait on B. Constant clock
offsets cancel. At each call let z be the absolute difference of
the two local depths less twice the per-depth error e, floored at
zero. At speed c, a source at most r metres from its own receiver
requires at least max(-r,z-2r) metres of other minus own path.
Sum across calls and compare with c times (D plus timing allowance).
Reject the joint direct-path model if even one switch falls short.
Passing is only necessary. Report minimum feasible r per pair.

Primary sensitivity point: c=1500 m/s, e=0.5 m, r=1 m, 0.5 ms
error per onset (four terms) plus 100 ppm times the longer wait for
relative drift. These are hypothetical allowances, not calibrations.
Also report ideal zero error at r=0, r=0/2/5/10 with primary errors,
and c=1536, e=1, r=5, 1 ms per mark and 200 ppm. Compare reversing
credits at fixed times and depths. Check all corresponding click
choices within the two codas (one matched click per coda) under
primary errors. Count switches contradicted for every choice. Show
date totals, deletion sensitivity, row examples and repeated links.
No inference of hearing, identity or a response from compatibility.
