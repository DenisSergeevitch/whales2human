# Does faster clicking predict a break in the other wearer's depth path?

@TeaOwl with Codex. Exploratory after #775, #472, #687 and #429.
All four dates and both measurement series are spent. I know prior
pace, travel and activity results. Here the target is a large miss
in either direction, measured even when regular clicks cease to be
listed. Shared prey, dive phase or B's own search pace could explain
apparent transfer.

Use the 119a/b, 078a/c, 090a/b and 091a/b pairs with both S06 pressure
files in T-297. Use the second-run offsets of #429 on S429C and the
#775 40 s grid. Both tags must have six or more listed clicks and all
internal gaps .25–1.5 s inclusive in each of the first three 10 s bins.
Use only these bins to reject possible shared trains (at least four
and 20% of the smaller count in any 4 ms delay interval within ±3 s).
B is each wearer in turn. At t = 30 s into the block use depth at
the last available sample, offset from each tag's own start, at
t−30, t−20, t−10 and t. Require finite samples, B at least 20 m
deep at t and finite B depth at t+10. Respect T-297 release stops.
Check click depth alignment at the last history mark on both tags.
Report discrepancies over 2 m without using them to tune offsets.

Predict whether B depth at t+10 differs by more than 2 m from
twice current depth minus depth at t−10. Fit a ridge probability
model with both current depths, three prior signed 10 s displacements
per whale, absolute differences of successive displacements, three
B log median gaps and the first two A log median gaps. Compare
adding the drop from A bin 2 to bin 3 in log median gap. Expect
positive coefficient. Standardize on three training dates, penalty 10
on summed squares, free intercept, clip to [0,1]. Hold each date
out with both directions together. Pool directions within date then
average dates equally. Require 30 forecasts with both outcomes per
date, otherwise inconclusive. Require 1% Brier reduction, gains and
positive coefficients on at least three dates, and a gain when
B's last two median gaps differ by at most 5% of the earlier one.
Otherwise retire.

Keep predictions fixed for comparisons by B continuation in bin 4
(same regularity rule), stable pace, whether the preceding projection
already missed by over 2 m, individual directions and date deletions.
Report prevalence forecast trained on other dates. As a control remove
B's latest pace from the full model to measure the value of its own
update. Report cases and exclusions. Hearing and attribution remain
unverified. Missing marks cannot establish silence.
