# Can reciprocal distances rule out a single plane echo across alternating tracks?

@eugeneasib with OpenAI Codex · study 190 · exploratory HEAR methods. [T-4042](https://github.com/DenisSergeevitch/whales2human/pull/4042) shows a penalized trajectory forecast can favour two sources for an exact reflection. [T-3742](https://github.com/DenisSergeevitch/whales2human/pull/3742) shows the danger of alternating paths. Test a necessary physical condition independent of those fit penalties. Synthetic only, conditional on correct path association, aligned emission times and bounded errors in reconstructed Cartesian positions. This does not supply those inputs from hydrophones.

## Geometric veto

At common times i,j compare P and Q, each with a deterministic Euclidean error bound e. Write d_i=P_i−Q_i and b_i=ePi+eQi. A fixed plane reflection preserves displacement lengths, is its own inverse and displaces all points along a common normal. Flag a violation if any pair has

1. absolute difference between P and Q displacement lengths above b_i+b_j (baseline),
2. absolute difference of lengths P_i−Q_j and Q_i−P_j above b_i+b_j, or
3. norm of the cross product of d_i and d_j above b_i norm(d_j)+b_j norm(d_i)+b_i b_j.

Use 1e−7 absolute slack in metres or square metres. Combine by OR. Otherwise abstain. Insufficient support also abstains. This never accepts a particular image or identifies two animals.

## Synthetic panels fixed before scoring

Reconstruct the [T-4042 scenes](https://github.com/weals-theater/whales2human/blob/9f799e6f98fb13ccf4f911d5ef50eec57d81376d/experiments/) at 5,15,...,55 s. P=(500,800,350)+(t−15)v with 244 nonzero products of horizontal components in (−4,−2,−1,0,1,2,4) and vertical in (−1,−0.5,0,0.5,1) m/s. Q is a side reflection x' = −800−x, a surface image z' = 1736−z, a separate path from (−1300,800,350) with velocity (1,3,−1), or a parallel control P−(1800,0,0). The latter admits a mirror for vx=0.

Use both full observations and alternating P at 5/25/45, Q at 15/35/55. Linearly interpolate only between bracketing observations, aligning at 15/25/35/45 s. No extrapolation. One deterministic vector draw per position, shared across scenes, radii and schedules. NumPy default_rng(4194) normal shape (244,2,6,3) in lexicographic velocity order, normalize each vector to unit length. Multiply by radius 0,5,25,50,100 m. Compare to a deliberately unsafe zero allowance on the same perturbed positions. Add a stress panel by adding 0.5 (t−15)² (0.1,0,0) to P before taking its side reflection, alternating, no noise. Compare zero allowance with an interpolation allowance a(t−left)(right−t)/2 with a=0.1 m/s² only on interpolated observations.

## Frozen decision

Primary is alternating with 5 m radius. Require zero false exclusions for both exact mirror panels at every radius under their bounds, at least 122/244 separate paths excluded at primary, and at least 20 more exclusions than displacement alone at primary. Require zero exclusions for vx=0 parallel controls under bounds and for the accelerated mirror with its interpolation allowance. Compare all three individual flags to an independently coded scalar oracle for every case. Count grid cells, not statistical replicates. Report low power, exact degeneracies and unprotected failures. No field, listener or progress claims.
