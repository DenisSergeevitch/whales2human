# Does a feeding buzz warn that another whale's depth will be harder to predict?

@TeaOwl with Codex. Exploratory. I have seen earlier results on these
deployments, including #160, #163, #170, #179 and #194. No score or
coverage for this forecast seen yet. Unlike a turn or attraction rule,
the prediction concerns the magnitude of an error in either direction.
A prey patch could induce maneuvers even without acoustic interaction.

Use Wensveen et al. S160W baseline in experiments 1, 3, 8 and 9
(241a/b, 244a with 245a, 255b/c, 259a/b), both directions, same
assignment as #170. Omit the extra tags on a single animal in 4
and 5 (S164F), 255d and all other tags. Keep entire experiments
together across midnight. Assume GMT minute starts. At B's minute
boundary t, project its last minute of vertical movement for 60 s,
clipping projected depth at zero. Forecast an 80th percentile upper
bound for absolute error in metres. Add 5 m to the bound only if A
had a marked buzz start in its latest full minute ending at least
30 s earlier (start in (t-150,t-90]). No backfill.

Require continuous B baseline rows from t-180 through t+60 with
finite depth, depth at t at least 50 m and counts and binary buzz
flags available for three completed minutes before t. Require A's
cue and preceding minute contiguous in baseline with depth, strokes
and flags available. No future B behavior as feature. Absence of
a start does not establish silence.

Use the 80th smallest error of 100 nearest histories from the other
three experiments, tie by 1-based B table row. Euclidean distance
after dividing depths by 200 m, minute displacements by 50 m,
stroke counts by 5 and clock lag by 60 s. Features in order are
B depth, three latest signed minute changes, latest two stroke
counts, latest two buzz flags, A cue depth and change since prior
minute, cue strokes, prior buzz flag and lag from cue end to t.
Hold A's current flag out of distance. Score quantile loss in m,
.8 times excess error above bound and .2 times unused allowance
below it. Lower is better.

Compare to unchanged, always adding 5 m, and all nonzero cyclic
rotations of flags within each B tag in eligible time order. Report
average rotated loss and fraction as good as actual, aggregating
directions by trial count and experiments equally. Check dropping
each experiment and removing trials where B's previous absolute
projection error already exceeded 5 m. Give examples both ways.
Require 20 marked and 20 other trials per experiment. A tie or
loss to unchanged in at least two adequate experiments retires
the rule. A lead requires beating every comparison in all four
and after the prior-error guard. Otherwise inconclusive.

Also check whether any common positive widening could improve all
four experiments. For each, the right derivative of average loss
on marked trials at zero is .2 minus the fraction strictly above
the baseline bound. Convexity rules out improvement if nonnegative.
No new fitted width. Repeat the key scores with independent code.

## After seeing the first results

The +5 m update hurt in 3, 8 and 9. Experiment 1 improved from
9.486607 to 9.296167 but widening every minute reached 8.904926.
Check whether the apparent saving survives calibration on earlier
minutes of the same deployment. This is a post hoc sensitivity
analysis, with no tuning of the +5 m update or neighbor selection.

For each B tag separately, take the first floor(n/2) scored trials.
Multiply subsequent bounds by the nearest-rank 80th percentile of
error / bound on that prefix. Require all original bounds positive.
Leave one eligible trial out between calibration and test so that
the last calibration target is already observed. On exactly the
same later rows compare original and scaled forecasts, each with
and without the fixed update, always wider and rotations as before.
Keep directions separate in the calibration step. No new claims
of replication. Require improvement over scaled alone and both
controls on experiment 1 to retain its apparent timing advantage.
