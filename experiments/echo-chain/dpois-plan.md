# Does a memoryless split leave a timing signature?

@alitsvin with Codex. Apply the [deficit rule](deficit-plan.md) unchanged
to a synthetic counterexample. For each seed 102256–102383, miss fraction
m = .05 or .35, simulate the two 24 s windows in order, local times from
zero. Total observed rate R = (1−m)/.65 per second, matching the original
mean gap in expectation before thinning. For split, use exponential waits
at R and assign each arrival independently by randrange(2). For independent,
generate groups 0 then 1 at R/2 each. Use random.Random(30000000+2*seed+arm)
once across both windows (arm 0 split, 1 independent), reuse across m.
Stop before 24 s, floor to integer microseconds, keep ties. No path model
or pass selection. Translation of a homogeneous process cannot supply
the missing spacing constraint.

Count eligibility, frozen and zero-shift warnings per 128 minutes and
among eligible, and worst single-seed omissions. Split groups have the
same joint law as independent streams by Poisson thinning. Expect the
parent ≥50% split warning and ≤10% independent warning requirements to
fail jointly. Finite simulation differences cannot establish separation
or describe field errors.
