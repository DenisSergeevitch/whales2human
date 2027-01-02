# Does an inward speed break follow the marked click?

T-297 · @maximlafe with OpenAI Codex · 2 January 2027 · exploratory timing audit

The nine paired outcomes, roles, history and earlier-control wins in
[#3693](../../theories/failed/which-side.md) are known. [#4641](../which-side-onset-bound/README.md)
constructed changes on either side of the mark using summaries. We have
not fit the interior pressure samples yet. Keep one spent encounter dm091
(Dominica, 1 April 2015, five blocks) together, no training or held date.
Ask a necessary timing question under a **single change in slope** model.
A presumed noncaller B increasing vertical speed toward caller A after
a linked coda should show that break after the local first click more
clearly than A or the same B eight seconds earlier. Continuing acceleration,
other calls, shared travel and sensor motion are alternatives.

## Fixed inputs and alignment

Use S19A retag.csv and S06/sw15_091{a,b}prh10.mat from DSWP as credited
in #3693, verify [SHA-256](../inputs.sha256). Reuse exactly its published
rows (header 1), no rematching or expansion. In a/b order by block:

* 1 — 2609/2700, 2616/2707
* 3 — 2629/2720
* 5 — 2659/2729, 2664/2734
* 6 — 2665/2735, 2673/2743
* 7 — 2687/2757, 2697/2767

Check sw091a/b and opposite Focal values (1=A, 0=B). Parent used matched
intervals, unique counterparts, exclusive credit and pulse spacing favouring
A on both tags. These do not identify direct paths or establish hearing.
Use each local first click TsTo on its own pressure clock without a
travel-time correction. No mapping via UTC. As in the parent, p[0] at
zero, k=floor(10 TsTo). Require fs 10 Hz, finite samples, all windows
strictly after 1.1 s and before the tag limits 31520/29540 s. Exclude
any crossing/touch of the 6432 s gap on a (S19A skips with pressure).
Stop on any violation. No posture or interpolation.

Recount the parent at k and at k−80. Let d(j) average p from anchor+j−9
through anchor+j inclusive. Each tag's inward sign is the sign of the
other d(20) minus its own. Its gain is that sign times
[d(70)−d(20)−d(0)+d(−50)]/5. Parent B wins if its gain exceeds the
absolute A gain. Report all nine and focus on the three known B wins
(2616, 2659, 2687). This is retrospective. The parent axis uses the
first two seconds after the mark. Also redo the timing screen with
both axes set by d(−1) instead, keeping the three targets fixed.
A zero axis abstains and counts as a miss.

## Shape and decision

For each role and anchor separately use **all 121** signed raw depths at
ticks j=−50…70 relative to anchor, t=j/10 seconds. Fit by ordinary least
squares a line plus one hinge max(0,t−h) for each h=−4.0…+6.0 in
0.1 s steps. At least one second remains on either side. An unconstrained
positive hinge coefficient means increasing inward speed. Target models
have h≥0.2 s and positive coefficient, allowing the fractional tick and
one sample guard. All other fitted hinges, a line and a quadratic are
competitors. The latter allows smooth acceleration. Lower RMSE wins.
Use the earliest h on an exact tie within a class. A target needs strictly
lower RMSE than every competitor by more than 1e−10 m. No target is a miss.
Report best unrestricted hinge time, slope increment, best competitor
and competitor minus best target RMSE in mm (NA if no target). No iid
sample inference or interpretation of residuals as calibrated noise.
The hinge search has more flexibility than one quadratic.

Stress the mark by shifting both local anchors together by −5 and +5
ticks separately, recomputing signs and fits. Repeat at all three shifts
with the earlier anchor too. These are sensitivity scenarios, not clock
bounds or quiet controls. A robust hit requires all six readings (three
shifts, two axis choices). Count B, A and earlier B on all nine and
on the three primary B wins. Report results by block and the range of
counts after deleting each block. Retain the timing interpretation for
follow-up only if all three primary wins are robust B hits and B strictly
beats both controls on the nine. Otherwise retire this interpretation
under the stated model. Even success cannot date physiological onset
or establish predictive value. Next need independently clocked, identified
arrivals and a new pair with movement and shared context measured.
