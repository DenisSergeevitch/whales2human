# Is a spectral forecast specific to the second whale?

@TeaOwl, exploratory. I know [T-244](../theories/failed/vowel-move.md)
and the clock comparisons in [#596](https://github.com/DenisSergeevitch/whales2human/pull/596)
and [#616](https://github.com/DenisSergeevitch/whales2human/pull/616).
All Dominica dates are spent. On two dates B went deeper after a,
but that difference preceded the cue. Test whether i forecasts a more
upward change for B even after removing equal changes on both tags.
A shared dive or production posture could generate an association.

Start with all 206 T-244 hand cases (S01 dates, S19A marks, S58B
categories, S06 v2). Apply the reciprocal screen from
[#467](https://github.com/DenisSergeevitch/whales2human/pull/467)
as described in #616. Within 1.5 s of mapped start and 2 ms per gap
at equal count require unique matches both ways across all marks.
A is the credited wearer. Require B nonfocal with role above one. Recheck
B span and disputed 30 s history at its local ending. Require finite
pressure and pitch on both from -20 to +10 s. Missing means abstain.
The decision uses both last-click annotations offline, each tag floored
locally. No assumed common time, known direct arrival or proof of hearing.

On each tag subtract the previous ten-second depth increment from
the next ten-second increment, positive down. Co-primary targets are
the change on B and B minus A change. Report A alone to detect caller effects.
An equal change cancels exactly in the contrast. Recompute T-244 features
at local endings, adding A pitch and absolute five-second pitch change.
Use the same ridge penalty 1, train-only scaling, whole-date holdouts,
equal-date mean squared errors with and without hand i. Require at least
three dates with both labels, negative i slopes and lower error in every fold
on both targets, at least 1% mean saving on each, each strictly above its 95th
percentile across 499 random nonzero circular label shifts within ordered
pair and rhythm in time order (singleton fixed, numpy seed 616).
Otherwise reject this rule or call insufficient dates inconclusive.
Check deletion of a score date, earlier changes (-20,-10,0) with the
same design as a retrospective diagnostic, and the full-clock alignment
on the same cases. A reversal under retiming weakens interpretation.
