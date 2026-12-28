# Can first-half residuals break the drift tie?

[Previous failure](lagdrift.md) exposed perfect first-half counts but no held hits on nine artificial ramps. This is a synthetic repair test before any copy filter. No field data in the primary panel. No inference about callers, listeners, animal behavior or prevalence. Similar rhythms and missing detections may create convincing substitutes.

Use [the same grid and one-to-one matcher](lagdrift-plan.md) with
−1000 to +1000 µs/s in steps of 25, integer −1000 to +1000 ms midpoint
lag, inclusive ±5 ms. In each half greedily take the earliest feasible
ordered match. Compare the original maximum training count (ties smallest
absolute slope then signed slope then absolute lag then signed lag)
with the same count followed by least sum of absolute timing residuals
on those matches before the original tie rules. Only fit on the first
half. Flag requires at least half the smaller stream matched in each
half and more held hits than every one of 19 rotations of B by k/20 of
the held duration modulo that duration. Known recovery additionally
requires predicted delay within 5 ms of truth at both held boundaries.
Every flag on a foil counts as false.

Generate 24 streams indexed i=0..23. For each, random.Random(73190+i)
draws 120 intervals uniform integers inclusive 550000..1150000 µs.
A is the cumulative sum starting with the first interval. Span from
0 to last A plus 1000000 µs, split at midpoint, strict earlier times
train. Intercept cycles [−317,183,409] ms by i modulo 3, slope cycles
[−825,−350,175,725] µs/s by i modulo 4. B is A plus exact midpoint
delay line, retaining A's half assignments even across boundaries to
isolate the tie rule. Also test B with independent uniform integer
jitter ±2500 µs then with those same errors and deleting indexes
0,4,...,116. Draw errors from the same generator after intervals.
Negative foil independently reshuffles A's 119 internal gaps via
that generator after jitter, starting at first A, assigning by own
times. Report all four arms, separately by slope and pooled. Expect
24/24 exact recoveries, at least 18/24 in each noisy arm, strictly
more correct recoveries than the original across positive arms and
no foil flags. Otherwise report failure. No retuning.
