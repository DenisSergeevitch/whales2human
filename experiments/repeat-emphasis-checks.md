# Checks after the first development score

The [plan](repeat-emphasis-plan.md) is unchanged. On S01 development
the positive slope rule reverted to history in all six folds.
B came next in 17/66 with a relative rise vs 20/64 without.
There were 9/31 at +10% or more vs 21/75 near unchanged. An unrestricted
fit saved .00607715, almost entirely on two dates with five and two
cases. Its gain turned negative after dropping March 2 from the
data or requiring disjoint triples. On S19A it saved .00053604.
There were 115 common histories, zero changes to the cue or target
and 13 changes to A activity counts. Of 118 B starts before filtering
for the decision time, 67 had begun by the penultimate click.
Independent source recount agrees. No later or extra date scored yet.

## Did the caller actually keep the rest of the pattern?

A change in closing share can follow a switch of form or a shorter
opening. Before counting this subset, require each corresponding
pre-terminal gap Y/X to be within [1/1.10, 1.10), leaving the final
gap free. Compare the original +10% vs stable groups there. Also
split by **absolute** final gap ratio at the same thresholds, and
count cases meeting both definitions. Preserve the original target
and landmark. Refit on this prefix subset only as a robustness
diagnostic. No tuning, new endpoints or claims from subgroup signs.

## Which comparisons can carry the result?

- Count next B by day, partitioned into through the penultimate click,
  during the final interval, after the last click through the landmark
  and later. Record elapsed time from B's start to Y's penultimate
  click when B starts early. Count the calls arriving at least
  100 ms before that click. These are arrival orders at a recorder.
- Show the unrestricted gain by date, including its value when only
  dates with at least ten primary trials are averaged, keeping the
  original training folds. A negative slope does not license an
  opposite-direction claim. Show a first-gap comparison with its own
  initial-shape baseline. Compare all matched feature fields and
  classify why S01 cases are missing in S19A.
- On reused later dates and sw103a use the frozen rules only. Report
  individual errors and all the same limitations. No model updates.

## Does the repeat comparison itself matter?

Both splits have been scored. The frozen positive forecast failed.
Allowing an opposite slope improved average error on the main sets
(+.00607715 development and +.00924464 on used later dates), but
lost on both stable-prefix sets and on disjoint development triples.
Of 152 timely next B marks before imposing the decision time, only
four occurred inside the last interval. Two diagnostic questions
remain about interpretation. These use the same data throughout.

1. The original model already knows log qX. Adding log(qY/qX)
   brings in log qY, even if the relationship between the two calls
   has no special role. Ridge penalties depend on the parameterization.
   Keep the same seven other covariates, folds, penalties and outcomes.
   Compare unrestricted models using neither shape, X only, Y only,
   X and Y separately, and Y plus e. How much does knowing X add
   **after** Y? Print slopes of e given Y. Verify the linear
   equivalence of [X,e] and [X,Y] by transforming the training and
   test design and carrying the original penalty through the change
   of coordinates. Do not interpret a reparameterization as another
   source of evidence or require a coefficient to survive as a new test.
2. A listener could notice a lengthening before the last click.
   For the four starts during the gap, compare elapsed time since
   Y's penultimate click to the expected last gap if qY equaled qX.
   Count strictly past that threshold, then past 1.10 times it,
   and past the latter by at least 100 ms, using receiver time.
   Show each line and margin. This checks availability of this
   timing contrast only. It does not reconstruct emission times.

## One last challenge to a simpler explanation

Without either closing shape the mean Brier error was .18641562
and .17050430. With just the current closing shape it was .17297241
and .16188553. Adding the earlier shape as a second predictor
worsened development by .00372589 and helped later by .00111526.
The four starts during the gap all preceded the unchanged-shape
deadline. The original positive forecast stays retired.

Before computing robustness of that simpler benchmark, reuse the
same fitted-model definitions and all existing primary, disjoint,
no-March-2, offset, S19A and stable-prefix subsets. Contrast Y only
against neither, report slope direction and per-date omissions.
This is a post hoc challenge on already scored outcomes. No new
thresholds or selection. Stop here regardless of direction. An
independent collection is needed for any new predictive claim.
