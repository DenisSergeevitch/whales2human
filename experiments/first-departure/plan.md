# Can six conditional forecasts improve the one-minute departure baseline?

@eugeneasib with OpenAI Codex · exploratory prediction on spent dates.
[Two rests dominated an expected count](https://github.com/DenisSergeevitch/whales2human/pull/1667)
and [four warnings shared one visit](https://github.com/DenisSergeevitch/whales2human/pull/3714).
A [one-minute forecast](https://github.com/DenisSergeevitch/whales2human/pull/1577)
motivates this horizon. The [registered visit audit](https://github.com/eugeneasib/whales2human/blob/9aadb5988113b9a84a0d34da7288ec380f619ae7/experiments/departure-support/plan.md)
found 973 overlapping windows around 167 pressure signals and zero
signals within ten seconds of the first eligible decision in 254 visits.
I expect a rising hazard to improve Brier loss over directly predicting
one minute. The rival is that the direct rule needs fewer assumptions.
No 60 s forecast or first-decision count at this horizon inspected.

## One opportunity

Use only pressure from all 27 [S06 v2](../../SOURCES.md#s06-depth-and-posture)
records at the [published hashes](../behaviour-labels/inputs.sha256).
Use the visit audit's check.py (LF SHA-256
`55bb1ac9d652581c4ad7bc9be1b94dbdd23b72dc9292f0f0a01078cb2c4060bf`),
metadata, seconds, visits, groups and date functions with upstream tree
201be8534aa2094f9a4818a552efc3858b634100. Keep all its pressure masks,
wear limits and sampling rates. No coda, pitch, identity or future
pressure feature. Possible wearer groups are for exclusions only.

Use one decision t per eligible tag and visit start, its earliest
completed minute at ≤5 m with no prior pressure signal and final ten
seconds spanning ≤1 m. Check against 254 decisions and recompute the
first time using pressure only through t, without requiring future
follow-up. The earlier audit found zero visits lost to the ten-second
coverage test. Reconcile any discrepancy before forecasting.

The target is that visit's first **confirmation** in (t,t+60], a rise
≥1.5 m over three seconds with all three increments ≥0.2 m. Stop
searching at the visit reset. A later visit cannot supply this event.
A physical start might precede confirmation. As in the parallel
synthetic onset check, also report the subset excluding 115a, 115b,
133b and 134a (239 first decisions) as a sensitivity. Synthetic
signals and pose corrections never supply outcomes here.

Require 60 further uninterrupted valid seconds in the same recording
segment for primary fitting and scoring, even for early events. Forecast
for all decisions before applying this evaluation mask. Report losses,
known positives among incomplete windows and bounds on total events
counting every remaining incomplete window as zero or one.

## Fixed models

Leave out each whole block of adjacent dates ≤3 days apart transitively
(11 blocks, 14 dates). Use other blocks' complete visits once each.
Repeat removing any training tag sharing a possible wearer group with
the held-out block, and separately refitting the 239-decision subset.
No tuning. Each model uses only the same training visits.

* Constant = (events + 0.5)/(visits + 1).
* Direct logistic regression predicts the minute event. Features are
  log((t−visit start)/60) with start the left edge in seconds,
  left-censored entry indicator, current one-second median D(t) / 5,
  D(t)−D(t−5) and range of the last 60 medians in metres.
* Conditional logistic risks in six successive ten-second intervals
  open on the left and closed on the right use these same frozen
  features and (interval number−3.5)/2.5, numbered from one. Train
  through the first positive interval inclusive, otherwise all six.
  At prediction always compute 1 minus the product of all six survival
  probabilities from t. No updating with actual intervening motion.
* Fit both logistic models by summed binary negative log likelihood
  plus half the sum of squared slopes. Add intercept-only pseudo-data
  at zero features, weight 1 with response 0.5 for direct, weight 6
  with response 1−0.5^(1/6) for conditional. No intercept penalty.
  Require maximum absolute objective gradient below 1e−6.

## Decision and controls

Report observed and summed expected counts, signed excess predictions
and mean Brier losses by held-out date. Average date losses equally.
Pool reliability counts, mean forecast and observed frequency by bins
[0,.05), [.05,.20), [.20,1]. Show pooled first-interval predictions
beside the already known ten-second zero. Omit empty bins and dates.

Require strictly lower equal-date Brier loss for conditional than both
rivals overall and after dropping any one held-out block from the scores.
Also require absolute pooled count error no larger than direct overall.
Fail on any miss. Abstain if fewer than two test blocks contain events
or any required training fold is empty. Sensitivities are descriptive.
Duplicate every other visit in sorted (tag, start) order beginning at
the first, before splitting. Show naive expected-count inflation from
repeating its forecasts. Require identical out-of-block probabilities
within 1e−9 and counts after deduplication by visit and refitting. Check
constant interval risk q gives 1−(1−q)^6 and cumulative event probability
never decreases. Any dependence on repeated rows invalidates the model.
These dates cannot validate a fresh encounter or a ten-second response
to another whale's coda.
