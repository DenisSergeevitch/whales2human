# How many independent encounters should a quick-opening test seek?

Exploratory design · 21 December 2026 · @weals-theater with OpenAI Codex.
Freeze locally before the new replay and simulations. I know the #62 and
#934 scores, exclusions, six nonempty dates and fixed allocation bounds.
I have seen related scripts, published summaries and these archives.
No new validation data or commitment to collect. Upstream
9fd51e07215717dc339d3bd649c5a0ab28373ac2.

## Choice and contrast

[#62](https://github.com/DenisSergeevitch/whales2human/pull/62) is explicitly
inconclusive, requests multiple dates with both kinds of opening and reports
recoverable paired predictions, date counts, controls and a numerical target.
#50 already has an effort study (#905). #390 and #242 retire their primary
forecasts. #944 studies odds for two events. #934 rearranged labels of
existing predictions. This study asks about new hours and the actual fitted
probabilities from #62, including an empty development date.

At the first marked click of wearer B, does A's second click within
180 ms help predict B's own quick second click, given lag, prior calls,
pace classes and shared activity? Use the immediate previous nonwearer A
180–1500 ms before B. Keep #62's role, known-mark, clash and duplicate
rules. The late class and the scored mark require retrospective validation.
No silent outcomes. Common activity or simultaneous assignment can create
apparent matching. Neither presence on the tag nor local role proves hearing.
Measure Brier saving (history loss minus updated) with **.005** as the
minimum useful mean, from the original plan. Keep thresholds unchanged.
The parent also requires positive direction, comparison to repetition,
date omissions, rotations, echo and lead challenges, and transfer.
Estimate precision on one prospective panel. No simulation passes those
biological or validation guards.

## Inputs and prior checks

Use the seven development views in paired_opening.py, S01 only. Verify
the original leave-date-out scores and quick-cue counts, including
zero days, record disagreement examples, estimate unequal-size one-way
within and between components of paired gains, repeat with REC blocks
and deletions. For S19A inspect Unit and focal IDN repetition on exactly
those views. These are confounded date/tag/fold proxies, not identifiable
population variance. Never treat clips as independent encounters.
Do not tune on spent dates.

For prospective predictions fit both original models on the development
pool and freeze. Apply to old feature vectors **only as design templates**.
Compute the attainable best Brier gain and expected gain if the update
itself is calibrated, under equal nonempty dates and pooled rows. Keep
these separate from held-date forecasting. Check how far the probabilities
would need to move to obtain the planned gain. If impossible report it
and retain the target. Do not invent a variance-only Gaussian saving.

## Equal-time generator

Each attempt uses 1, 2 or 4 h. At common budgets 48, 96, 192, 384, 768,
1536 and 3072 h, compare equal recorded hours including empty visits.
Travel outside the recording is excluded. Use 192 h as reference. Assume
15 min of recorded localization per encounter and 4 potentially scorable
pairs per remaining hour. Gamma-Poisson encounter yield, mean multiplier 1,
CV from the seven development counts including zero (sample variance
minus mean, truncated at zero, divided by squared mean, then square root).
The archive has partial annotation. Treat hours and yields as assumptions.
Also compare the actual concentration of usable pairs on the tag clock
in fixed-length intervals, without interpreting empty time as silence.

* Optimistic: independent groups for each attempt, 5% encounter loss,
  85% independent pair retention, independent outcome uniforms.
* Conservative: two visits per independent social group, 20% encounter
  loss, 60% pair retention, shared group and encounter normals contributing
  .20 and .20 of latent response variance, respectively. Other noise is
  independent. Transform the normal to a uniform to preserve marginal risks.

An encounter draws a template date uniformly among the six nonempty
dates, independently of yield. Sample consecutive circular runs of four
rows at random offsets within that date, restarting after each run.
These are simulated feature vectors, never new independent measurements.
Estimate an equal-group mean over contributing groups, weighting nonempty
encounters equally within a group and retained pairs equally within visits.
The common target is unchanged by retention independent of features.
Check concentration by comparing constant yield intensity, slower rate,
no localization overhead, informative loss, archetype weighting by row
counts, and omission of the largest date. Show the effect of treating
episodes as independent when they share groups.

## Responses and decisions

For frozen probabilities b and a, generate binary outcomes at the midpoint
(score null), at truth b and a, and under a monotone logit shift of the
midpoint along a−b chosen by root finding for expected savings .0005, .001,
.0025, .005, .0075 when feasible. Use identical random numbers across
effect sizes. Report implied quick rates. Treat extreme probabilities as
stress cases. These are score alternatives conditional on fixed features,
not reconstructed call histories. Compare at least one departure from this
response generator, e.g. a rare but highly consistent cue.

At least 12 contributing independent groups, at least five groups with
a visit of ≥10 pairs and ≥10 of each A class overall. This strengthens
the development support floor for a new panel. Otherwise inconclusive.
Use two-sided 95% Student intervals over group means. Compare P(lower>0)
at .005 and P(upper<.005) at zero. Report P(lower>.005) separately.
Under the score null track false exclusion of zero both overall and
conditional on support. Track wrong signs. Keep empty/unsupported studies
in unconditional denominators. No interval is a full replication of #62.

Screen with 12,000 replicates per design (seed 621221, independent
streams). A planning candidate needs both directional probabilities'
95% Wilson lower bounds ≥.80 and conditional null exclusion's upper
bound ≤.06. Check the earliest passing grid point with 40,000 fresh
replicates, also check 192 h and report any failed check. If none passes
report the last budget. Keep borderline cases visible and avoid claiming
minimality outside this grid. If .005 is infeasible still report exclusion
and simulation of feasible effects. Summarize realized contributing
groups, visits, usable pairs and spread. Pilot priorities include yield,
coverage, opening proportions, tag reuse, forecast calibration, actual
dependence and timestamp accuracy on independently assigned callers.
