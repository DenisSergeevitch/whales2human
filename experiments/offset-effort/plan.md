# T-50 | How to spend a fixed number of recording hours

21 December 2026. Local plan before replay or simulation. Exploratory.
Parent [#50](https://github.com/DenisSergeevitch/whales2human/pull/50).
Upstream main 9fd51e07215717dc339d3bd649c5a0ab28373ac2. I read the
published estimates (including the seven counts, weak swaps and stronger
B lookup), code and credits, and obtained the input files. I have seen
group summaries. I have not computed case losses, components or operating
characteristics. No holdout is being opened. No commitment to field work.

## Choice and scope

Choose #50 for its original 5 ms target, recoverable case losses, explicit
local placebo, one selected tag per development date and open request for
localized pairs. #37 and #39 would also need motion files. #131 has
unverified negative windows. #651 forecasts finish order, #891 injects
motion into existing records, #828/#845/#848 measure repertoire coverage.
The new question concerns precision per hour for a fixed paired forecast.

Use S01 [Sharma et al.](../../SOURCES.md#s01-dominica-dialogues) as pinned in
inputs.sha256. Reproduce only the non-motion analysis in ../offset.py,
including the seven held-out date folds and exclusions in ../offset-plan.md.
Do not import S06 or impute pressure. Use [S19A](../../SOURCES.md#s19a-retagged-deployment)
only for the selected focal tags' Unit and IDN repetition. Record time
effort as assumptions. Dates proxy encounters. Neither REC nor tags are
additional independent encounters. Report omissions and individual reversals.

At B3 predict time to B's last positive annotated continuation within
2 s. B is local role 1, A another local role whose second click lies
strictly between B1 and B3. Compare context ridge versus adding A's
first-gap duration projection. Both are already underway. Gain D is
absolute error of context minus that of update in ms. Positive helps.
Keep the published minimum worthwhile mean gain **5 ms**. This is a
forecasting threshold, not perceptual. Estimate the average over independent
groups, equally weighting nonempty encounters within group, then
episodes within encounter. Rival: local repertoire, shared timing,
segmentation or correlated errors. A recording cannot establish reception.

## Calibration and scenarios

Report unbalanced one-way moment decomposition (within-date SSE/(N-k),
between-date MS minus within MS divided by the effective group size,
also before truncation), leave-one-date sensitivity and an upper planning
value from inverting Q(tau)=chi2(.025,k-1), weights 1/(tau²+s²/n).
Treat as a sensitivity scale only. Check REC clustering and report the
bound mean |forecast difference|. A date is confounded by tag and fold,
and folds share training. These data cannot identify biological variances.

For 1, 2 and 4 recorded hours per attempted encounter use equal total
recording hours H=24,48,...,480, then 600,720,960,1200,1440,1920 if needed.
Compare H=96 regardless of minima. No travel in H. First 0.25 h per
encounter is recorded but unusable for settling, coverage and localization.
Assume 4 eligible opportunities per usable recording hour before loss.
Draw a gamma rate multiplier per encounter, mean 1, CV from seven counts
(Poisson-corrected sample variance over squared mean), then Poisson with
independent thinning. This deliberately borrows unevenness, not a rate.
No eligible observations means abstention, never a zero gain.

* Optimistic: retain 85%, 5% whole-encounter loss, distinct groups,
  no between variance, no within-bout inflation.
* Conservative: retain 60%, 20% whole loss, two encounters per independent
  group, half of between variance shared, between SD max(Q upper, 2.5 ms).
  In runs of four usable episodes assume residual correlation .20, exact
  remainder. Within variance from S01 for both. Also cross between SD
  alone (zero vs high) with each observation regime, and evaluate no
  settling time and a slower rate (2/hour). Stress selective loss.

Generate Gaussian mean scores conditional on counts, with group,
encounter and residual terms. This is a moment model of D for *new*
samples, not a waveform or a refit or guaranteed attainable shifts.
Simulate means 0, 1, 2.5, 5 and 7.5 ms with common random draws.
Flag scenarios beyond the observed forecast-separation ceiling as
stress only. Check a non-Gaussian residual alternative at fixed H.
Compare with naive independent-episode inference under the null.

## Decision, precision and stopping

Use a two-sided 95% Student interval for the mean of independent group
means, with at least 10 nonempty groups. Otherwise inconclusive. For each
design seek both >=80% chance that lower >0 at true 5 and >=80% chance
that upper <5 at true 0, with two-sided false detection at zero controlled.
Report P(lower>5) separately: detecting a change does not certify that
it exceeds 5. Also show exclusion of zero, wrong signs and uncertainty.
Count abstentions in the denominator. 12,000 trials per cell, seed 50261221,
first grid H with both lower 95% Wilson limits >=.80 and upper Wilson limit
for two-sided false detection <=.06 (one point numerical tolerance,
nominal .05). Recheck chosen cells with 40,000 fresh draws. Report
median usable groups, encounters and episodes and 10–90% ranges. No
interim testing. A design that fails verification is flagged. Independent
recount and analytic variance check before reporting.

Only the mean gain versus history is sized. This does not size the joint
#50 pass rule. Before a separate confirmation lock both models trained
on development only, B-only nearest-neighbor lookup, local swaps, motion
control, clocks, localization and blind endpoint audit. Require fresh
independent groups. Pilot attrition, group links, durations, gain spread,
selection and the attainable bound before fixing a new budget. Do not
call a positive forecast a listener response or a translation.

Planned replay from root: python3 -I experiments/offset-effort/replay.py "$D" "$OUT"
then python3 -I experiments/offset-effort/design.py "$OUT" .
