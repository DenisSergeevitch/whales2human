# Does another buzz ending improve a forecast from the target's own trajectory?

@embriodead with Codex. Exploratory follow-up to [T-246](../theories/current/buzz-ends.md).
I have read its counts and examples, #330 on mark reuse, #236 on travel
and the descriptions of #402 and #440. The six discordant wins are known.
I have not scored the following forecasts or opened the source tables.
These are the same encounters. The contribution is a test of predictive
value across all decisions, including unmatched cases and outcome ties.

Use S101B Data Sheet 1 and T-246's audited boundaries, clocks and joint
windows (S95T, S101T, S148M via #119). Reuse buzz_ends.py. Separate
assigned wearers, no assumption of proximity, receipt or precise clocks.
At t = 5, 10, ... seconds into an ongoing B buzz, require B onset and
t+5 in joint coverage. Take the most recently started other buzz A
active at t-5, abstaining on ties or absence. Cue if that mark ended
by t-2. Predict this B mark ends by t+5. Retrospective annotation
task, no inference of silence. Both animals may be at a similar stage
of a pursuit. B may already be slowing or turning.

For every B decision (including those without a donor for training only)
take four consecutive complete 500 ms bins ending in (t-0.5,t] for the
last bin, inside B. Require finite rates and depths. From the OTHER two
whole deployments take the 20 nearest such decisions of exactly the same
B age by squared Euclidean distance on these four features:

- mean rate of last two bins / 50 Hz
- difference of that mean from previous two-bin mean / 50 Hz
- last mean depth / 100 m
- signed depth change from first to last bin / 2 m.

Break ties by B ID. Abstain below 20 candidates. Use Laplace probability
p = (ends+1)/22. No A information enters this history forecast.
If cued, move one fifth of the remaining distance toward 1, otherwise
keep p. The direction follows #246. Primary gain = history minus updated
mean squared probability error (Brier), over all scorable A/B decisions
per deployment. Also give cued counts, errors, misses at 0.5 (>= predicts
end), and mean gain under random cue permutation within date, ordered
tags, B age and A old flag as in #246. This fixes activity and timing
strata but breaks the link within mixed groups. Show how many discordant
#246 comparisons history alone ranks correctly, ties and missing scores.

Test dates separately (199, 182, 186). Require >=5 cued and >=5 uncued
scored on a date. Nonpositive gain on any adequate date retires the
fixed update. A lead requires three adequate dates, beating zero and
the permutation mean on each, positive gain after dropping any single
test mark in either role and after +/-1 s shifts of each tag in both
roles (fixed coverage, redo eligibility and training). Otherwise
inconclusive. Give per-date deletion ranges, equal-date leave-one-out
means and first scorable decision per B. No trial-level significance.
Also bound every common nonnegative fraction of remaining probability
by the exact quadratic Brier optimum on each date. Hindsight only.

Run python -m experiments.buzz_history ../whales2human-inputs/sheet.zip --rows
from the repository root. Print enrollment, scores and row IDs for
independent checking. Recount key forecasts separately from the CSVs.
If unsuccessful, do not search for a better cutoff on these dates.

## After scoring

Brier gains were -0.0101915, +0.0005372 and -0.0205950 in deployment
order. The first and third dates lost despite doing better than the
mean shuffle. To locate that difference, split the original gains
by whether scored strata contain both cue values. Check which cue
and outcome cells lost coverage. Bound the gain from reinstating
missing rows, giving each omitted cued end up to 0.36 (p=0) and
all other omissions zero at best. These are descriptive checks,
not changes to the rule. Keep the primary verdict.
