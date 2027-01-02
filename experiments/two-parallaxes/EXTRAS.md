# Further probes, specified after the first look

The pilot based on T-4535's archived floating-point vectors suggests direct 26.48
and 15.24 ms (not rounded certificates). Projecting a 5° spatial cap with the
actual elevations gave about 35.27 and 24.21. Preserve both even if any further
test fails. The most disputed vector is on lander 384, event 9, B. The raw
three mast lags already suggest mostly a change of elevation after leveling.
Quantify the effect with all six channel pairs.

* Hold the legacy geometry data and switches fixed. Also bound each angle
by outward millidegrees. Besides ±6°, use a single ±5.1° if every relevant
absolute observed elevation is <=11°, proved with sine comparisons. Use actual
gaps and, separately, allow every eligible displacement in [-64,64] ticks. In
the latter, enlarge the set by making this independent of the measured angles.
Take the minimum over the same original two windows and local repick. Compute
the critical delay, minimum baseline and uncertainty budget for 15 ms.
* A deliberately looser proof uses a one-sided lower bound on the far angle
to B with no constraint at all on its elevation, or on the far bearing to A.
It uses only A and B horizontal bearings and a cap on A elevation at the short-gap
receiver. B's interior angle there exceeds 90°. Use monotonicity of the sine ratio.
The reverse bound uses only the larger gap. Check that the result holds for
the 3D conflict without substituting a better fitting peak.
* Consider every combination of the quality-passing broad, low, high and
repicked directions (omit the conditional alias replacement, then check it
separately) on the three necessary rays. Keep the two original cases, also
record the failure of coverage and any failure under that enlarged uncertainty
set. Do not infer that the direct-path ray belongs to that set.
* If time permits, use parallax consistency at both sources for a stronger
finite-range bound. In a separate diagnostic inspect how far a different admissible
pick or a larger angle could change the answer. A hypothesis requiring
additional measurements is explicitly conditional. A minimum below 15 from
an inequality cannot establish a fast physical counterexample.
