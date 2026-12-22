# Transfer the fixed movement forecast in #18 to six later dates

@TeaOwl, exploratory. I read #18 including its negative development
scores, inspected S01 labels and the S06 inventory, and know earlier
project results including F04 and paired-tag checks. No movement
scores for this transfer inspected. All dates are spent. The six
later dates are disjoint from the training dates in #18.

## Frozen comparison

Use the [original rule](https://github.com/DenisSamilton/whales2human/blob/bd2eb29d43b1da9a8bc95af03e8b472b3f825f5e/experiments/acceleration-plan.md).
Predict the natural log of population SD of acceleration magnitude
on B from one to eleven seconds after A's fifth click arrives at B's
tag. Add log(1.25) when the first four intervals sum to less than
0.5 s. Shared activity and B already moving could explain any gain.

Train once on all seven #18 tags 106a 114b 119a 061b 078a 085a
090a. Check the 376-event leave-date-out development replay first.
Freeze the program before later scoring. Use one view per subsequent
S01 date, 091a 097a 100b 115b 133b 134a. Keep role 1 as presumed B,
all other local roles as potential A. No inference about source
identity or perception. Additional attribution check excludes test
openings matching any role 1 five-click prefix on another tag that
day within 2 ms per gap, independent of clock. This deliberately
also removes possible real donors. Do not use other views as trials.

Reconstruct S01 clicks by decimal addition. In fifth-arrival order
then CSV order exclude other marks within 5 ms of any opening click
observed by the fifth. Exclude earlier five-click openings starting
within one second with all gaps within 2 ms. Take at most one
forecast per 12 seconds before coverage checks. As in #18 use the
release limits minus 30 s on training dates. On later dates require
available sensor windows. Also check cases with pressure above 5 m
at onset for tag attachment sensitivity.

Use S06 native sampling rate and floor time times rate. Extend the
10 Hz convention by rounding offsets to nearest sample (half up).
Keep usable windows at nominal time and +/-0.5 s. Require finite
features and positive SDs. Use log SD in two consecutive ten-second
windows from 21 to 1 seconds before onset, mean pressure and pitch
in each half of the latter window, plus counts of B and other
annotated starts in the preceding [-21,-1) seconds. Standardize on
training only. Ridge penalty 10 with unpenalized intercept.

## Disproof

Compare equal-date squared log error. Report date and event counts,
wins, misses, exclusions, leave-one-date-out ranges and an individual
counterexample. Require at least three dates with a fast opening
and ten fast openings overall. Otherwise inconclusive. Retire the
transfer for nonpositive savings at adequate coverage. A lead must
also survive deleting each date, both clock shifts, attribution and
attachment checks and beat the mean of all nonzero rotations of
fast flags in time order per test date (singletons unchanged).
Check SD growth before onset and repeat without already rising B
activity. A single whale's body movement proxy cannot establish a
response. Verify independently from source rows and sensors.

Run python -I experiments/later_motion.py DATA --rows using S01
and S06 v2 with NumPy and SciPy. Print training replay, test
locators, errors, controls and omissions.

## Scoring details before sensor replay

As in #18 primary errors average within fast openings then across
dates containing any, the only decisions where forecasts differ.
Also report all decisions. For rotations compare savings on the
same number flagged per date, averaging over all nonzero shifts.
Fit each clock variant on correspondingly shifted training data.
Use floor indices and round each offset independently at native
rate. Subdivide the earlier 20 seconds using offsets -21, -11, -6
and -1 seconds. Onset pressure is the sample at floor(onset * fs).

## After transfer scoring

The error rose from .50854748 to .51849088 on 68 fast cases.
Removing either 12.5 Hz date changes the sign. To check sample
density, map both of those series to a 10 Hz grid by taking the
last sample at or before each grid point. Keep training unchanged.
Require identical selected rows and show the two date scores. This
cannot undo hardware differences or identify an effect of sample
rate separately from date. Preserve the primary result.

## Attribution audit after seeing all outcomes

S19A has 157 rows for sw133b with Focal blank throughout. On the
five other test tags the Focal counts by local role agree with
the working convention. I already know the sign reverses without
133b. This is a sensitivity analysis of the original transfer.

Join each retained S01 decision to S19A using REC, nClicks, onset
and first four gaps to the nearest microsecond. Require one match
and Focal equal to zero. Report missing, ambiguous, blank, focal
and nonfocal separately. Keep all original training rows and fit
unchanged. Score supported decisions, then also require no matching
role 1 prefix on a different recorder. Check both against the same
rotation and date deletion rules. Show the contributions of dates
where flags can actually move. Do not infer a wearer from a blank
or assume the two tables are independent. Recheck the join with
tag, time and all intervals separately.

Strict matching gave 65 nonfocal, 41 blank and 26 missing. Fast
savings +.01354747 vs +.01788953 shifted. The planned independent
tag check recovered 25 additional nonfocal cases with a different
REC and left S01 line 2898 unmatched. Before rescoring this second
join, retain every gap and the onset within one microsecond on the
same tag, require equal count and a unique match. Show results with
and without the other-recorder screen and the mixed-date subset.
Preserve the strict version. This is another sensitivity check.
