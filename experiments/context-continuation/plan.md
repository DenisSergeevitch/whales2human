# H11 and H13 · Does an expected sequence change how long a whale clicks?

23 December 2026 · @danissimov · `research/context-continuation` · Exploratory

The live fork check found [#1832](https://github.com/DenisSergeevitch/whales2human/pull/1832)
on next role (merged), [#1835](https://github.com/DenisSergeevitch/whales2human/pull/1835)
on surprise and [#1836](https://github.com/DenisSergeevitch/whales2human/pull/1836)
on expected endings. None tests these two outcomes. We have already examined
the same recordings, including durations, counts, timing and rough eligibility
counts. No test set remains untouched. Hold the two verdicts separate.

## H11 · Are equally shaped calls briefer in a more predictable context?

H08 compared different shapes by overall
frequency. [T-1111](https://github.com/DenisSergeevitch/whales2human/pull/1111)
predicted a joint category of type and tempo. Here we compare two occurrences
of the **same relative shape**, same number of gaps and same tag wearer within
the same recording segment. The prediction is a positive slope of log duration
against contextual surprise. The rival is ordinary repetition and a change of pace.

- Use H08's time-scale invariant shape on complete
  wearer calls with at least two gaps, all 15–600 ms inclusive. Encode each
  adjacent gap ratio as + if ≥1.25, − if ≤0.8, otherwise =. Duration is the
  sum of gaps. Exclude disputed and possible-release calls. For each B require
  a unique onset and the immediately preceding wearer start U within 30 s,
  itself unique among wearer starts, valid by the same rules and ending strictly
  before B. Never substitute an older history.
- Estimate a shape transition table from all such eligible U→B training
  events, including singletons. For target shape s use
  p(s) = (n_s + 0.5)/(N + 0.5(V + 1)), where V counts distinct target
  shapes observed in training. Let q(s|u) = (n_us + 4p(s))/(n_u + 4).
  Surprise = −log2 q. Call this a useful measure of predictability only
  if its mean log loss beats the marginal on the eligible B calls in both
  panels. This diagnostic aggregates by date.
- Within each REC and B shape in onset order, compare every adjacent pair
  of eligible occurrences. A call may appear in two differences. Compute
  later minus earlier log duration. Baseline predictors are differences in
  log mean gap of U, log number of U gaps, log onset separation U→B,
  U shape equals B shape indicator and number of non-wearer starts in the
  preceding 10 s before B (left inclusive). Full adds the difference in
  surprise. Fit the regression in both directions by including each row
  and its negative once, score only chronological differences. A second
  baseline predicts zero change. No clipping.
- Report pairs with distinct surprise (absolute difference above 10⁻¹²)
  and fixed predictions restricted to pairs where neither B repeats U's
  shape. Require positive gain on at least 10 such pairs in each panel
  for support. This is a retrospective conditional comparison. The target's
  shape would not be known at onset.

## H13 · Does one voice's unexpected continuation predict another's?

[H09](../anticipated-ending/results.md) predicted A's remaining duration. Here use the
**excess number of annotated clicks** above the expectation from A's
opening. If two voices extend or compress their calls together, that excess
should forecast more clicks by B even after B's own opening is audible.
[T-38](https://github.com/DenisSergeevitch/whales2human/pull/38) tested
reaching a sixth click given five. [T-684](https://github.com/DenisSergeevitch/whales2human/pull/684)
predicted final length. Both share Dominica recordings. We fix equal
half-second intervals after click three. The rival is correlated opening
tempos with no predictive value in deviations from their usual continuation.

1. For each role build a library of clean triples with two gaps in
   [15,600] ms. Apply [H02](../second-gap-surprise/plan.md) opening collision and echo
   rules to **both** roles, keeping all other rows when checking marks.
   Require all declared gaps present as retrospective quality control and
   no disputed wearer credit. Require click three plus 500 ms strictly
   before any buffered release cutoff. Count subsequent annotated clicks
   in that same coda in (0,500] ms after click three, including zero.
   Do not use any later interval to predict the continuation.
2. At B's third click predict this count. B must be in the wearer library
   and have a unique start. Require the immediately preceding start in
   REC to be a unique non-wearer A within 10 s, and the most recent prior
   wearer start U unique among those starts within 30 s. Both must be in
   their respective libraries, their half-second windows closed ≥100 ms
   before B's onset. Reject any other onset during B's first three clicks.
   No replacement. No inference about unmarked calls or a reply probability.
3. For each A and B predict its count by the mean count of the 32 nearest
   clean training triples of the same role class (wearer or non-wearer,
   use all if fewer), irrespective of pairing. Use H09 squared distance
   between the two log gaps, rounded to 12 decimals, then source row.
   The cue is A's actual count minus its forecast. Report the nearest
   predictor against the class training mean on A and B in these cases.
4. Predict B's count with log seconds for both gaps of U, A and B, U's
   continuation count, logs of A→B and U→B onset separations, numbers
   of B and other starts in the prior 10 s, and predicted A and B counts.
   Full adds A's excess only. Clip predictions below zero at zero.
   Compare also to B's nearest prediction alone. Report the gain with
   A's window closed ≥300 ms before B. Hold the full model fixed and
   rotate just the excess over all nonzero shifts within REC and A role
   on groups with differing cues. Average loss over shifts per case.
   Require ≥10 movable cases and lower error than shifts, both nearest
   predictors better than their class means, and positive gain at ≥300 ms
   with ≥10 cases per panel for support.

## Shared rules

Use the [pinned S19A CSV](../second-gap-surprise/README.md#repeat-it) and [H12 split](../coda-boundary-tempo/plan.md)
with the same REC boundaries, decimal rounding, duplicate-tag, disputed
wearer and release rules. S01 is overlapping and unused. One primary tag
per date. No candidate identity verified by audio. No evidence of actual
receipt, tag attachment through every call, or continuous observation.
Use the seven development dates leaving each date and known repeat wearer
out. For later dates train only on development excluding the scored wearer.
For every training row recompute learned cues with that row's own date
and wearer excluded from the outer training pool. Use [H02 ridge](../second-gap-surprise/plan.md)
with population scaling, unpenalized intercept and penalty 10. Natural
logs except surprise. Report slope with all development cases.

Primary loss is mean squared error per date then mean across dates.
Gain = 100 × (1 − full loss / baseline loss). Show date breakdown,
drop-one-date ranges without refitting and largest misses. Refit all
features and models excluding the development date with most scored cases
for that question, first tag alphabetically on ties.

Require ≥30 comparisons on ≥3 dates in each panel. H11 also requires
≥10 pairs with different surprise per panel. Nonpositive primary gain
on a supported panel or nonpositive development slope on supported
development fails the rule. For exploratory support require ≥2% gain,
improvement on most dates, lower error than the second baseline, positive
gains after refit, positive slope and the question-specific checks above.
Otherwise inconclusive. Keep failures. Test with synthetic examples,
independently reconstruct cases and refit the primary models. Never
tune on later outcomes.
