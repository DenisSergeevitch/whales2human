# Was the clock trained on the wrong kind of start?

T-3500 · 26 December 2026 · last exploratory extension

The [chronological replay](plan.md) gave 18.22 log units for the
joined rule. In the [recalibration check](relative.md), allowing
each date one free shift shared by both arms defeated the proposal
(log ratio −2.39235). A single shift on all dates did not. The
per-date nuisance fit gives each day its best calibration in
hindsight. More importantly, the original rate curves are trained
on starts with **no other voice within a second**. That excludes
the very pairs used to define joining. An apparent deficit after
joining might be a calibration failure from that training choice.

Keep all 767 selected events and every primary rule, including
the earlier-only date split, the 0.01/s additions, the plain-case
newcomer, training dispute checks and the exclusion of test-day
dispute information. Try these two changes.

1. In T-1806 training switch clean from True to False. Allow all
   undisputed training starts, including the ones with another
   voice within a second. Recompute training pace medians and rate
   tables. Report new sample sizes. Keep each original prediction
   event, age bin and cue choice. Repeat the two primary arm
   scores, date signs, 2015 and 2016 splits and both single and
   per-date recalibration challenges. Report how many primary
   joined and plain events fell on a zero fitted W or C rate before
   adding .01, and compare the new zeros. Predict that the new
   joined log product **falls by more than half**. Count failure
   explicitly. This is the final training contrast.
2. Can a date adjustment be learned without seeing the future?
   For each of the two training rules separately, use a fixed
   prior on each date's log-odds shift, common to both arms.
   At the beginning of each date reset weights to (1,4,6,4,1)/16
   on shifts j log(2)/2 for j=−2,…,2. Adjust the C odds by half
   on joined marks only. Mix the predictive probabilities before
   observing each outcome. Update weights by their Bernoulli
   likelihood of that outcome. Compare the joint sequential
   likelihood with the same best date shifts under no cue effect.
   Check by direct integration of the five complete likelihoods
   on each date. Repeat with no joined adjustment as a control.
   A score higher than 20 is the same illustrative benchmark.

Do not replace the failed earlier comparison, select a training
rule as confirmatory or interpret a shifted rate as evidence of
hearing. This is a retrospective sensitivity on the same pinned
S19A inputs. Cross-check clean=False with direct exposure counts
on training dates and verify identical evaluation keys.
