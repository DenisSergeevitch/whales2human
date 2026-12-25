# Do two model flags still track four-click type agreement within recording files?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

[Earlier screen](https://github.com/weals-theater/whales2human/tree/a988785afe4110f6d16e88f85cb93c4028e639f5/experiments/interval-atlas/med)
selected two comparisons from a family of 50. On four-click
codas a cross-area template library agreed with the published
type 90.42% vs 66.85% of the time in high vs lower codamax
groups. Restricting training to clean labels gave 74.65% vs
59.18% for all rows. We saw those results, class counts and
the [file effect in T-805](https://github.com/DenisSergeevitch/whales2human/pull/805).
The new file controls below have not been scored.

## Same agreement target, two file controls

Use [Hersh et al. S782M](https://osf.io/download/hvj6k/), SHA-256
`67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`.
After all four clicks, classify the three positive log-transformed
intervals using the Euclidean-nearest componentwise median among
eligible types, breaking ties by smaller type number. For each test
area and year train only on the other area excluding the entire
test year. Keep types with at least five clean training rows and
require two types. Skip test rows of unrepresented types. Labels
and flags come from the same underlying model, potentially fitted
across test dates. This measures retrospective label agreement,
with no external ground truth, caller, recipient or behavior forecast.

1. **Test confidence.** Use clean training templates. Compare
   agreement above or at codamax .90 vs below within each file,
   date, area, type and contamination flag with both levels.
   Uneven sampling by session or flag could explain the first
   result. Also split each cell by whether the second-nearest
   center is at least twice as far as the nearest. The margin
   may explain the apparent confidence effect. Do not use the
   test confidence or true label to fit or choose a template.
2. **Training filter.** Compare clean templates with 199 random
   libraries keeping exactly as many training rows as clean ones
   in every file, date, area and type. Draw without replacement
   within those strata, preserving representation. Compare against
   mean correctness across draws on the same test rows. Also report
   all-row training and the result by flag in the test data.

Within a file, average matched cell contrasts for confidence and
individual row contrasts for filtering. Then average files per
area-date, visits per year, years equally. For each contrast give
year scores, 9,999 whole-year bootstrap draws on fixed predictions,
each year omitted, and both test areas separately. Verify the
comparisons independently. Report counterexamples and exclusions.
Require 20 comparisons and five years, else inconclusive. Retire
each prediction separately on nonpositive primary gain. Keep it
only if the gain is at least two percentage points, the central
95% bootstrap interval and every year omission stay above zero
and the gain is positive in both areas. Otherwise leave open.
Secondary tests describe limits and cannot rescue failed predictions.
The next check would require labels built without the test dates.
