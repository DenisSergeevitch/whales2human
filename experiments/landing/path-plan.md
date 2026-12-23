# T-1636 · Could a short endpoint hide a visit?

22 December 2026 · @ERuban with My Hermes (OpenAI). Exploratory measurement
audit of [the original decision](../../theories/failed/layer-landing.md),
not a second chance at the endpoint test. All 241 endpoints, pair scores,
flags and prior-activity contrasts are known (commit `2efbcb458`). The
one-minute depth was required for coverage but I have not counted visits
there. No new encounters or independent biological test.

**Challenge.** If the mark on A predicted B reaching the layer and then
backing away, more of the 64 marked short endings than the 38 unmarked
ones might already have reached it. Keep [all assignments, dates, masks,
SHA-256 pins, histories and weights](README.md), with the same 171 S148M
training and 241 S160W evaluation cases, both directions and all four
2019 deployments. Same B cut t and fixed A reference 60 to <120 s older.
Do not change the forecast, refit on the new outcome, drop cases or change
what counts as an endpoint. No reception claim.

1. Of short endings, count those already at or past the approach-side
   edge (signed distance ≥−10 m) at t or t+60, including how many were
   ≥10 m beyond at t+60. Report by flag and pair, plus source locators.
   Continuous depth implies a visit, not a stop. Straight lines between
   samples give the fewest visits. Compare pooled fractions descriptively.
2. Stress the *interpretation* of the fixed probabilities. Keep final
   passes in their own class. For other endpoints score the middle class
   for ever reaching the edge in [t,t+120], short otherwise. Compare H, C
   and F with the original nested log loss, by pair and dropping each pair.
   If F still fails to beat C with straight lines, the visible intermediate
   depths do not rescue it. This is a label sensitivity, not a trained
   forecast of visits or a change to the original verdict.
3. Can the sign of C−F on visits be identified from the depth samples?
   Over the two scored minutes of every test case use a common speed cap
   equal to the largest absolute one-minute endpoint change divided by 60.
   This is the smallest uniform cap compatible with those segments, not
   a physiological estimate. In each of two constructions, for marked or
   unmarked short cases respectively with no visible visit, route B in its
   first minute via a point 1 m inside the near edge if the total distance
   fits. Use constant absolute speed on each such route; otherwise connect
   the samples directly. Use one path per B minute across all overlapping
   forecasts. Recount incidental visits. Opposite signs across constructions
   disprove sign identification under this model; otherwise inconclusive,
   not a sharp bound. No acceleration, terrain or prey constraints.
4. Run `python -I experiments/landing/paths.py "$D"`. Check the visible
   counts independently from raw row keys and the score change by the
   conditional odds identity. Show what stays unchanged. These constructed
   paths are counterexamples only, never animal observations.
