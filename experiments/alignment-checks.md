# Pre-stress lock and follow-up to the paired alignment plan

The [plan](alignment-plan.md) at `4a47e6d` failed on the development
dates. Of 273 linked openings, 97 had one wearer label and no conflicting
click. Removing 31 overlapping windows left 66 forecasts. Date-mean
absolute errors were 8.11256° from history and 8.58930° with the cue.
Holding the caller's axis fixed gave 4.77426° vs 5.28998°. One +10°
heading perturbation reversed the joint saving. The five-second,
10%-of-gap rule stays retired. Run the committed version on the spent
April 1 date separately, without changing any choices based on it.

## Additional diagnostics on development data only

Of 31 joint closures, eight coincided with B turning away from A's
initial axis, including S01 rows 1350/1501, also discussed in #49.
These counts and the original errors motivated the following checks.
They are exploratory and cannot rescue the prediction.

- Is the difference just a weak baseline? Add the same positive adjustment
  to a forecast of no change. Show errors for both the pair and B.
- Does the choice of which axis to freeze matter? Measure B's angular
  closure to A's **final** direction as well. For a robust counterexample
  require positive joint closure but negative B closure to both directions
  at all nine combinations of B clock shifts −0.2, 0, +0.2 s and heading
  shifts −10°, 0, +10°. These are retrospective perturbations. Report
  counterexamples, individual ranges and sensitivity by date. No threshold
  search. A role reversal would change the interpretation.
- To audit the roles, use the [Assayag et al. table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
  as in #13. Require unique same-tag marks within 2 ms of onset and
  each of the four gaps, and agreeing focal flags. Following the cautions
  in #71, #76 and #85, use the median of the first five within-click
  pulse intervals (at least three in 1–7 ms) on each view. Compare to
  tag-specific medians over at least ten other valid focal openings
  per tag. Call it supportive only if the medians are >0.20 ms apart
  and both views within 0.10 ms of A's median. Report abstentions.
  Shared annotations, aspect and possible upstream use of pulse spacing
  make this a consistency check, never independent identification.
