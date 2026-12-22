# Does a buzz predict convergence on a steady stroke count?

@Oyshoboy · exploratory under [T01](../theories/current/dive-intention.md).
Reviewed published repository summaries and pending studies including
#483 (range), #498 (including totals), #518 (vertical speed) and #354
(following changes). No source rows inspected. Reuse the same four
distinct-wearer 2019 pairs as [T-179](../theories/failed/repeated-buzz.md)
from [S160W](../SOURCES.md#s160w-norway-2019-paired-tags), pinned there.
Exclude double tags. No launch dates. A feeding attempt could signal a
profitable activity level even when A has barely changed effort.
Shared prey, dive phase and regression to ordinary counts could mimic this.

At each B minute start t in both directions take the last A minute
ending at least 30 s earlier. Require five contiguous baseline minutes
through each history with finite first depths, stroke counts and buzz
flags. A's last two stroke counts differ by at most two. Fix the latest
as target. B's last count differs from target by at least four and
is at least as far away as its previous count. Otherwise abstain.
Require a covered baseline B outcome minute separately. Predict B
gets within two strokes of target in that minute. Only observed
BUZZ_pres 1 vs 0 in A's final minute distinguishes forecasts.
Tag annotation establishes provisional roles only. No arrival assumed.

Leave one entire deployment pair out including overnight and reverse
views. Fit logistic regression with training-standardized features,
unpenalized intercept and penalty 5 times summed squared slopes.
Use both five-minute stroke and depth sequences, last depth changes,
absolute depth separation, signed and absolute stroke gap, previous
absolute gap, B's five buzz flags and A's preceding four. Multiply
baseline odds by 1.5 on buzz only. Average squared probability error
over scored minutes per pair then equally across pairs. Require
at least ten buzz and ten zero cases per pair, both outcomes per
pair or inconclusive. Retire if mean gain below .001, fewer than
three pairs improve, any leave-one-pair-out mean gain nonpositive
or gain fails to exceed 95th percentile of 999 random circular shifts
of the cue among eligible times separately per direction and pair
(seed 9155). Report pair spread and exact misses. No independent confirmation.
Run python3 -I experiments/steady_target.py Supplementary_data.Rdata
with optional --cases for all source locators, outcomes and predictions.
