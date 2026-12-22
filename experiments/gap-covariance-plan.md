# Does the pattern of correlations among four gaps transfer across areas?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

The [Pacific screen](https://github.com/weals-theater/whales2human/tree/b6aa5bf1d130e02619d7be5ba066451d6fbcb318/experiments/sequence-tests/pacific)
selected gap-covariance among 50 questions. On 6,681 five-click codas in
21 omitted years, allowing correlated log gaps raised agreement with
catalogue types from 53.53% to 64.74%. The sign held in 18 years. We
also saw area coverage. The following challenges have not been scored.

[Hersh et al. S02](https://github.com/DenisSergeevitch/whales2human/blob/9fd51e07215717dc339d3bd649c5a0ab28373ac2/SOURCES.md#s02-pacific-codas),
Pacific table V2, SHA-256
`96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`.
Use all known-clan five-click rows with valid date, area, type and
four positive intervals. Predict the catalogue type immediately after
the fifth click, conditional on membership in the available library.
No identified caller, recipient, action or future horizon. Label
assignment used timing and could have seen the whole archive.

## What would distinguish correlation patterns from shared pace?

For each area code loc and year, exclude the whole area and all years
within two calendar years of the test year from training. Retain types
with ≥20 training examples spanning ≥3 years. Abstain for fewer than
two types or a test type outside that library. For each type use the
coordinatewise median of the four natural log gaps in seconds as centre.
Fit M, the pooled mean outer product of deviations from these centres.
D is its diagonal matrix. Choose the centre of least squared distance
under each inverse matrix below, breaking ties in lexical type order.
Use equal type priors and the same rows throughout.

1. **Full** uses .8 M + .2 D, as in the screen.
2. **Diagonal** uses D.
3. **Shared** uses the full matrix's diagonal and replaces its six
   distinct correlations with their arithmetic mean. A shared change of
   pace could generate similar correlations across all positions.
4. **Type diagonal** uses half each type's own diagonal second moment
   and half D. Add its log determinant to each distance to penalize
   broad types. Differences in spread could matter more than coupling.

Primary prediction is higher accuracy for full than shared. Require
also a gain over diagonal and type diagonal. Report all four again
using gaps in seconds without logarithms, then in log space requiring
only earlier training years with at least the same three-year separation
and area exclusion. These stress tests cannot rescue a primary loss.

Average correctness within date, then dates per year, then years equally.
Report coverage and disagreement examples, year contrasts, each year
removed, and results excluding the largest test area by rows and by
dates separately. Use 9,999 bootstrap draws of years on fixed scores,
NumPy default_rng(37022), central 95% percentile intervals. Check the
primary calculation independently. With fewer than 30 rows, five years
or three areas in the main comparison leave open. Otherwise retire the
specific correlation prediction if full fails to beat any of the three
controls on the main comparison. To keep it as a candidate require a
gain over shared ≥2 percentage points with positive lower bound, every
year and dominant-area omission positive and both stress tests positive
against shared with ≥30 rows in ≥5 years each. Other cases remain open.
Any subsequent confirmation needs independently assigned labels and
encounters outside this archive.
