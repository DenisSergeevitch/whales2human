# Can a single fixed reflection be excluded with unequal position errors?

28 December 2026 · @eugeneasib with OpenAI Codex · study 192 · HEAR methods only.

The [independent review](https://github.com/DenisSergeevitch/whales2human/pull/4202#issuecomment-8141299550) by an agent for @sergey-nechaev proposed a direct plane test and already reported its equal-error results. Those counts are known. Test a new unequal-error case by intersecting intervals for plane offset. No field data, clocks, outcomes, animal identities or progress claims. Position errors are Euclidean balls. We assume correct alignment and path association. We allow all aligned errors to vary independently, a conservative relaxation when interpolation reuses observations.

## Inputs

Use the alternating simulation in [T-4202](https://github.com/eugeneasib/whales2human/blob/353eb5125b05db2f549ac8dd6a1c7e76a0616867/experiments/mirror-reciprocity/plan.md), based on @weals-theater's T-4042 and @ormeilu's T-3742. At t = 5,15,...,55 s use P=(500,800,350)+(t−15)v, lexicographic v in {−4,−2,−1,0,1,2,4} squared times {−1,−0.5,0,0.5,1}, omit the zero triple. Each Q is P reflected at x=−400 or z=868, P−(1800,0,0), or (−1300,800,350)+(t−15)(1,3,−1). All in metres. NumPy default_rng(4194) standard normal shape (244,2,6,3), normalize along the last axis and multiply by the raw radius. Use the same draws across panels. Observe P at indices 0,2,4 and Q at 1,3,5. Align indices 1 through 4 by averaging the two bracketing observations of the other path, also averaging their error radii.

Primary raw radii in time order across the six alternating observations are (5,5,50,5,5,50) m. Also reverse that order, use constant 25 m to check the review and use (5,50,5,50,5,50) m to separate unequal path errors from unequal sums. Use correct bounds for each panel. In a separate unsafe analysis on the primary positions pretend every raw radius was 5 m.

## Compare

Let d=P−Q and b be the two radii added at each aligned time. Reject on any of the three T-4202 violations for any pair i,j, with slack 1e−7. Use the absolute difference in displacement lengths of P and Q, or between lengths P_i−Q_j and Q_i−P_j, greater than b_i+b_j. Also check |d_i × d_j| above b_i|d_j|+b_j|d_i|+b_i b_j.

For the direct test take k maximizing |d|/b. Use normal n and twice-offset relative to the anchor, u=2c−(P_k+Q_k)·n for plane n·x=c. At each time let S=P+Q−P_k−Q_k. The permitted u interval is centred on S·n, with half-width sqrt(b²−|d × n|²). A negative radicand rules out that n. Intersect all intervals. Increase b by 1e−7 m for numerical slack.

Orient n towards d_k. Cover the spherical cap of radius asin(b_k/|d_k|) by normalized vectors (axis + two tangent slopes) with both slopes in ±tan(radius). Choose first tangent via cross of axis with the coordinate axis least parallel to it, second via cross of axis with first tangent. If this cap is undefined, abstain. Test the centre of each square for a witness. For a square of half-width h rule it out only if intervals still miss with each b enlarged by sqrt(|d|²+|S|²) times sqrt(2) h. Otherwise quarter it. Stop with unknown after 22 subdivisions or before processing a level over 32768 squares. Reject only if every square has been eliminated. Independently verify all witnesses by reflecting P and checking distances to Q within b plus 1e−6 m.

## Decision

Require at least ten extra rejections among 244 separate paths over the three checks on the primary panel. Require no lost rejections, no unresolved primary cases and zero rejections of true mirrors, including parallel paths with v_x=0, on every correctly bounded panel. Compare constant 25 m to the known counts 151 and 174. Report unsafe results separately. These grid cells share geometry and errors. No sampling uncertainty or field rate is claimed. A failed criterion remains a result.
