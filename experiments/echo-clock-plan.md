# Can a surface return distinguish an 11.27 s pressure shift?

21 December 2026 UTC · @weals-theater with OpenAI Codex · exploratory

[#429](https://github.com/DenisSergeevitch/whales2human/pull/429)
and [#488](https://github.com/DenisSergeevitch/whales2human/pull/488)
cannot decide how to join the April codas to depth. Here we test a
possible timing check on a **different** record with marked echoes.
A surface round trip should follow the pressure trace at the supplied
times better than at either shift. A monotone ascent, an unknown
range bias or the way echoes were selected could mimic agreement.
No timing result transfers a clock correction across deployments.

## Prior access and inputs

[Tønnesen et al.](https://doi.org/10.1098/rsbl.2020.0134),
[Dryad v1](https://doi.org/10.5061/dryad.tqjq2bvwg),
[open copy](https://zenodo.org/records/3981161), S-AZORES-ECHO from
[#444](https://github.com/DenisSergeevitch/whales2human/pull/444).
We know that PR's prey and rhythm results, the paper, marking tool,
variable layout, first cell shapes and sample counts. No surface delays
or depth values examined for this test. The 27th depth vector has
39,055 fewer samples than duration times 25 Hz. Exclude any dive
differing by more than one sample in absolute value, allowing 1e-5
sample float tolerance. Assume first sample at dive_start. Use the
two files in echo-clock.sha256. Check the 27 index pairs, tag and
rate. Stop on incompatible schema. One whale and one deployment, no
training, no evaluation elsewhere. Dives are repeated measurements.
At the end of the record recover an alignment, with no prospective
behavioral forecast, listener identity, second caller or horizon.

## Frozen rule

Use the first listed knot in each nonempty surface cell (click cue t
and delay d in seconds). No interpolation of echo tracks. Drop nonfinite
or nonpositive delays and nonfinite cues. Reject every repeated cue
within a dive and class to avoid giving a single click several votes.
Require a cue in the same dive's CLclean within 1 ms. For each offset
s = 0, ±11.27 s, linearly interpolate depth z at t+s and t+d+s.
Keep only cells with finite, covered depth at both times for all three
offsets. For sound speed 1500 m/s, use the residual in metres

    r(s) = 750 d − (z(t+s) + z(t+d+s))/2.

This short, vertical return approximation assumes a nearby source and
a flat surface. It could fail on off-axis, earlier or clipped clicks.
Compare raw median |r| and **median |r − median(r)|**, computed anew
per dive and offset. Fitting the nuisance median separately gives
each clock its own best constant correction under absolute loss.
The centered score asks what survives removal of a simple bias.
Linear depth trends alone cannot distinguish clocks after centering.

A dive needs ≥5 retained surface tracks. Abstain with fewer than five
such dives, fewer than 50 retained tracks on them, or lack of both
earlier (indices 1–13) and later (14–27) support. Give dives equal
weight. Primary margin is the smaller of the two mean centered errors
at the wrong clocks minus mean centered error at zero. Require ≥1 m
overall, strictly positive after deleting any one dive and strictly
positive separately in both halves. Also require lower overall raw
error at zero than at both shifts. A missed gate defeats the prediction.
One conjunction, no p-values on this single animal.

Report all per-dive errors, attrition, a worst individual residual and
the deletion range. Repeat descriptively with the last knot, at 1480
and 1530 m/s separately, and with one sample added to both lookup
times (allow coverage to change). As specificity controls apply the
identical first-knot procedure to bottom and prey tracks, reporting
their own support and scores. No alternative can reverse the primary
verdict. Source selection may have used pressure and labeled returns
may not be independent. Never use this test to infer a response.

Run python3 -I experiments/echo_clock.py D using NumPy and SciPy.
Check with a second implementation from the same two pinned inputs.
