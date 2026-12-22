# Within-wearer context check

[First plan](pulse-passport-plan.md) unchanged. This secondary audit
was conditional on access to synchronized sensors. Access to the S06
archive is now possible. Coverage of named deployments and earlier #71
results are known. No scores from this analysis have been inspected.

Use FORK, TBB, LAIUS and JOCASTA, the four known repeat wearers with
at least ten focal marks on two dates in S19A. Use all available
checksum-verified [S06](../SOURCES.md#s06-depth-and-posture) files on
these ten deployments. Quote missing files and nonfinite values.
Use p in m and pitch in degrees, sample floor(TsTo times actual fs),
zero-based. Use S19A tag seconds directly. This measures body posture,
not range, orientation relative to a listener or independence of labels.

Within a tag, for each qualifying series in the initial plan, find
two other series with equal click count, at least 2 and at most 300 s
apart from it. For depth seek one within 5 m and one at least 20 m
away. Separately for pitch seek one within 5 degrees and one at least
25 degrees away. Require their absolute time offsets from the anchor
within a factor of 1.5. Choose minimum absolute difference of offsets,
then smallest total offset, then earlier close and far CSV lines.
No cross-tag comparisons in these controls.

For each triple subtract the absolute IPI median difference in the
near-context pair from that in the far pair. Report tag medians, their
equal-weight mean, direction and range dropping each tag. Count positive
and negative differences. Repeat with disjoint triples in anchor order
per tag. A consistent positive excess would challenge invariance. Treat
support below five deployments or fewer than three wearers as sparse.
Do not relabel animals based on these checks. Even null results cannot
demonstrate invariance. Separately compare reference and return median
depth and pitch over the actual ten-coda samples. This is exploratory,
not a new split or fitted correction.
