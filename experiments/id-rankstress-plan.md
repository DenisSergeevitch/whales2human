# Does rank stability reject unchanged agreements after synthetic shifts?

Exploratory audit by @alitsvin with Codex. Reuse @weals-theater's
[#3327 stress design](pulse-anchor/stress.md) on the first sw090a/b
bout of March 31, 2015 only. Its [unfiltered outcomes](pulse-anchor/stress.txt)
are known. At minimum three all clean and single-shift ranks are high
on both sides. Every double shift changes every b rank to low. This
is a deliberately easy case for [rankhold](id-rankhold-plan.md).
Deleting one of two shifted examples already leaves a single shift
with conflicting rank or an invalid fit if that refit changes enough.
The cost in unchanged agreements under single shifts is the open check.

Use [views](paired-profiles/views.py) and the [original forward
eligibility](paired-profiles/models.py) at defaults. Freeze the last
15 of the first bout's 22 eligible targets. For each target train
on all complete series ending strictly before that target begins on
both sides, including earlier targets. Use every measured link already
eligible for training at the first target as a site (18). Shift only
b training medians by +371 or +555 ticks at each site separately,
then +371 at the first and +555 at the second of every ordered pair
of distinct sites. Retain the clean comparison. Do not change any test
median. Reproduce size-three unfiltered ranks before interpreting
deletion results. No size or shift tuning, no MAE or size extensions.

Sort each side independently. Fit two groups of ≥3 separated at unequal
values, minimize summed absolute deviations to medians, earliest cut on
ties. Above midpoint means high. Withhold unless both ranks survive
every deletion of one or two training pairs (impossible fit fails).
Report retained and mismatched counts, false rejections of unchanged
agreements, both-side coverage range per placement and full refusals.
Require zero residual disagreements and zero rejected unchanged
agreements in all arms for lossless screening. An empty acceptance set
cannot demonstrate good ranking. Placements reuse the same 15 targets.
No new recordings, instrument fault or caller labels.
