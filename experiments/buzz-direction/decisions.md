# T-368 decisions

## Before whale scores

[Original plan](https://github.com/9yocat-rgb/whales2human/commit/228ddd5f2a7741f0bc0ca5b1940e0ed3b9e57d7a)
and [draft #368](https://github.com/DenisSergeevitch/whales2human/pull/368).
All dates exploratory. Reconstruct the minute comparison at
[#339 revision 51e08e8e](https://github.com/ildarshidullin-png/whales2human/blob/51e08e8e8be8237243dc6226d267ce27fbf9efc9/experiments/buzz_copy.py)
from the inputs, without running that branch. Keep its extra donors
only in this audit. Its risk difference conditions on B's previous
two flags, a 20 m depth split and change exceeding 10 m up or down
within each ordered pair. For each cell with n1 marked and n0 unmarked
A minutes, weight the difference in B start fractions by n1 n0 / (n1+n0).
Also check the physical keys in all cells, including those with no contrast.

Use numeric times in tenths of a second. Issue at B's depth measurement.
For each five-minute history, include end depth, log(1 + nonnegative
depth), signed and absolute last depth change, signed net and summed
absolute changes, and last and mean stroke counts. For B include its
two flags before the three zeros. Add A's four flags before the cue,
both movement histories as above, absolute difference between endpoint
depths, and cue lead in seconds for context. A's end depth is the next
boundary after the cue, already past. Require that depth, even at the
end of a deployment. No tag names, inferred states or later measurements
enter the models. The binary endpoint is a **new marked start**, not
the onset of all clicking.

Standardize on the training rows, penalize the sum of squared slopes
by 5 in summed logistic loss and leave intercepts free. Use the same
penalty for all three fits to limit unstable slopes in small groups.
No tuning. The prespecified odds ratio 1.5 compares an extra start
against zero at fixed predicted probability q. Larger score savings
favor the cue. A nonpositive derivative of **saving** at zero rules out
a benefit for the entire positive-weight family by concavity.

Use exactly the same B rows, histories and q when substituting a later
A flag on common coverage. Shift residuals by an independently drawn
nonzero number of eligible slots per ordered pair, leaving singletons
fixed. Start each phase with NumPy seed 20261220. Use add-one upper tails.
For descriptive uncertainty enumerate all ordered resamples of the
deployment means with replacement and report 2.5% and 97.5% quantiles.
Also delete each group and each 600 s clock block of decisions in turn.
Keep fitted forecasts fixed. These checks do not turn individual minutes
into independent trials.

Only synthetic data scored before this commit. With seed 368, two 12,000
minute grids offset by 30 s, marginal probability .25 and one-way
copy probability .20, forward and backward pooled differences were
+.099958 and +.100046. Hiding subsequent measurements and flipping
cue and outcome flags left a synthetic decision's features unchanged.
Restricted the future calculation to measured flags after a warning on
missing synthetic controls. No data-based adjustments.

## Development and transfer freeze

[Frozen scorer](https://github.com/9yocat-rgb/whales2human/commit/0ea00ebf031ab420c849e0fbd4c48681b989115d)
with `--dev --details`. Earlier S148M data only. The audit found
5,551 transposes among 5,874 forward comparisons. After separating
roles there were 44 returns in 494 decisions. Equal-group log loss
went from .38850831 to .39074077. Savings were +.00155020 on 199,
−.00695635 on 182 and −.00129125 on 186. Shifted residuals tied or
beat the saving in 819 of 999 draws. The future control did better
on every group. Dropping group 182 changes the mean sign.

Thirteen decisions had some B buzz time in the oldest of the three
prior minutes. All had zero marked buzz time in both more recent
minutes. On the same predictions, omitting the 8, 2 and 3 cases left
savings +.00129953, −.00778010 and −.00218930. S160W lacks this field.
Earlier groups had different rates. On 182 the mean context forecast
was .0815 for 10/49 returns and on 186 it was .1845 for 6/84.
In the checks, split the saving derivative into a within-direction
covariance and a part from mean errors. This descriptive calculation
uses outcomes and cannot update a prediction.

Keep the scorer, features, group weights, gates and odds adjustment
unchanged for the four S160W pairs. Run without `--dev` once. The
2019 comparison and the full #339 overlap count have not been opened.
A separate implementation will check the selected rows, direction
overlap and forecasts. Replays are verification only.

## Transfer and correction

[Transfer freeze](https://github.com/9yocat-rgb/whales2human/commit/743f2f82f23392e4603e6a426e66a7e3ea23039f).
51 starts in 411 forecasts. Context .41297787, cue .40299300, but
only 259 improved. Leaving it out gives −.00147595 saving. Retire
the prediction under the plan. Keep this score.

My **separate #339 reconstruction** did not reproduce its denominator.
The first version gave 13,516 forward pairs and 12,223 reversed,
11,050 in common, differences +.02822478 and +.02689420. Its first
three groups alone gave 5,551 common out of 5,874 forward as recorded
above. Those audit numbers are invalid. An insertion search can return
the last or first bin when the required grid minute lies beyond the
deployment. Limit the start-to-start separation to [60, 120) seconds
in that reconstruction, exactly the intended slot. The new forecast
already requires both the A end boundary and a lag in [30, 90)
seconds. Check byte equality of the forecast section.

The corrected reconstruction now gives 11,795 forward pairs, 11,771
backward and 11,050 in common. Both differences round to #339's
+.0265 and +.0247. The corrected earlier groups shared 5,551 of
5,562. The output from the first `screen 199` line to the verdict,
including all 905 forecasts, remained byte-identical.

Additional diagnostics after opening the result, without selecting a
new rule. Check how the result changes when weighting decisions equally.
For 259 inspect both directions, blocks, prior activity and timing
against nearby shifts. Use the derivative to bound the possible
benefit of changing the weight in hindsight. These checks cannot
overturn the decision.

## Independent recount and additional checks

The separate enumeration starts at the earlier record, checks both
possible recipient histories on that edge and obtains the two contrasts
from 2 × 2 tables. It agrees with the corrected reconstruction. Of
745 missing transposes, 705 involved 255d as caller. The other failures
were 29 baseline exclusions, nine edges and two unknown histories.

Starting from A and solving the ridge fits by augmented least squares
reproduced all 905 forecasts within 1e-9. Decision weighting saves
.00136123. A common positive weight must be at least .14287153 by
the tangent bound to save 1%. At that weight both 245 and 255 lose.
The 259 gain is positive in both directions. Exchanging the cue flag
with one two minutes earlier, one minute earlier, one minute later
or two minutes later gives +.002406, +.025101, +.002804 and +.011351,
all below +.044367. These substitutions keep roles, q and eligibility
fixed and can use unavailable information.

Six starts in 24 decisions warrant a check on dependence. Within each
2019 recipient group contiguous baseline minutes at ≥20 m together,
cutting at unknown marks. Count how many such stretches supply starts
and how many contain both cue values. Also keep only the first eligible
decision per B gap, resetting after a marked B minute or a break in
that stretch. Check B's prior motion using the same ±10 m change bands
as #339. These retrospective descriptions address dive phase and repeat
opportunities. They are not another test set.

## A favorable sensitivity result

On 259 the six returns lie in six different stretches of B at depth.
Keeping only the first eligible decision in each gap leaves 49, 18,
18 and 10 transfer rows. Unexpectedly, savings are now positive on
all four pairs (+.004516, +.002235, +.012777, +.080555). There are
only 14 returns and one pair has none. This is a retrospective subset
of the issued forecasts, below the original sample floor.

Before interpreting this change, compare the subset with B alone,
the same future substitution and rotations within direction. Check
whether any single decision changes the sign, split savings between
starts and zeros, and show earlier groups too. Reuse all original
probabilities. No refit or new claim. Verification will reconstruct
the first decisions by a second, chronological scan.

Deleting one decision on 241, 245 or 255 reverses that pair's first-only
saving. B alone beats the update on 241 and 255. Of 999 rotations, 14
match or exceed the equal-pair saving. One earlier group loses outright.
The separate chronological scan agreed on all counts and savings.
That check also revealed sustained prior movement on the six 259
returns. No inference of a movement triggered by the clicks.

Two final checks of context on the same issued scores. The S160W
control mask includes some post-session minutes (Wensveen et al.,
§2, Table 3). Show the subset before the first break in either tag's
initial baseline run. On 259 count returns with the same signed trend
(above 10 m down or up) in each of the four completed minutes on B.
The earliest ends before A's cue begins. This window was picked after
seeing the six movements and is descriptive only.

Initial baseline only leaves 39, 64, 134 and 24 decisions, with savings
+.018581, −.010580, −.002188 and +.044367. All six 259 returns had
four minutes of steady travel by that definition, three up, three down.
One local recount initially stopped on arithmetic with a missing value.
Checking each input for missingness first allowed the recount to finish.
In the checker I also corrected the descriptive 199 slope split to group
by ordered pair instead of just A. Within and between terms went from
.003595 and .002513 to .004141 and .001966. This changed no total,
forecast, eligibility count or 2019 diagnostic. **Retire the fixed
update.** Only a fresh paired sample could test the first-decision lead.

As a final timing check, locate the newest fully completed A minute
at each of those six starts on 259, without the 30 s buffer. In two
cases (259b rows 44022 and 44140) the newer A minute was unmarked.
Keep the planned labels. This check is conditional on B starting and
cannot estimate an alternative forecast score.
