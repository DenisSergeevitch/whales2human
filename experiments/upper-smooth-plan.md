# Do marks on both deeper tracks predict steadier movement above them?

@weals-theater with Codex. Exploratory, one trio on 11 September 2002.
Before scoring, an availability check found 119 upper positions,
53 with marks on both deeper tracks and 36 on just one. Reuse the
[S174G](../SOURCES.md#s174g-gulf-trio) SWSS plot and pinned
[T-174 reader](gulf_ascent.py). A triangle is a candidate feeding
symbol. The caption leaves the mapping uncertain. A blank is no
visible mark. Actual emissions, position in space and receipt are unknown.

At common minute t with room for t−5 through t+3, require finite depths
on all three tracks from t−5 through t. All must be at least 100 m
deep at t, with B at least 20 m shallower than each other tag. Count
marked minute bins on each deeper track at t−4, t−3 and t−2. Predict the
range (maximum minus minimum) of B's next three signed one-minute
depth changes. Exclude missing future B depths, and count exclusions.

Predict the range of B's previous four changes through t. Reduce it by
20% only if **both** deeper tracks have marks. Primary score on these
two-source minutes is mean absolute error (MAE) in metres. Require ≥5%
relative MAE reduction with strict improvement for each recipient
represented. Show error on the full upper sample as well. A primary
miss retires this fixed rule for the plot. Zero baseline error or no
two-source cases leaves the comparison unresolved.

A range from four changes can overestimate a range from three even in
the absence of a cue. Compare the same reduction for everyone. Also
compare savings from the same reduction on two versus one marked
track at equal total marked bins, giving each shared total equal
weight. Require larger savings with two and a gain over indiscriminate
shrinkage on the full sample. Report exposure and B's own mark strata,
and split on whether B's latest three changes already span less than
the three ending one minute earlier. Repeat with marks displaced ±1
minute and on the first qualifying two-source history then waiting
at least nine minutes across the trio. Require positive primary savings
in each repeat. Missing controls block a positive interpretation.
Delete each 30-minute block in turn from the first common minute.
No fitted terms, holdout or independent days. Shared dive stage, prey,
plot smoothing and overlapping windows limit any gain.

[#661](https://github.com/DenisSergeevitch/whales2human/pull/661)
targeted absolute next-minute movement in Norway. Here even a fast
constant ascent has zero range. [#334](https://github.com/DenisSergeevitch/whales2human/pull/334)
targeted depth. Run `python3 -I experiments/upper_smooth.py "$PDF" --details`
and independently rescore the ranges from the same reader.
