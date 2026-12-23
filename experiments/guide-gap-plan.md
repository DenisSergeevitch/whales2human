# Is a gap that distinguishes similar forms repeated more precisely?

@weals-theater with OpenAI Codex · 22 December 2026 · exploratory before scoring

Use [Pacific S02](../SOURCES.md#s02-pacific-codas) v2 and
[Mediterranean S782M](../SOURCES.md#s782m-mediterranean-dialects).
For the error-direction check also use [Dominica S01](../SOURCES.md#s01-dominica-dialogues)
historical keys 1–4930. These catalogues are familiar. Prior screens
found up to 158 and 161 type-year comparisons with five calls on
each side in the first two catalogues, before the restrictions below.
No precision or confusion scores seen. [#1130](https://github.com/DenisSergeevitch/whales2human/pull/1130)
scaled spread by typical duration. Here test contrast with nearby
forms while controlling for gap size. No caller, listener or motor
claim. Labels themselves can depend on the timings.

Use complete consistent dates, known group and type, positive
gaps, 4–10 clicks. Group within area and clan (S02), area and
dialect (S782M), clan and unit (S01). Within date and click count
drop later copies strictly within 2 ms on every gap of a retained
record in file order. Repeat retaining copies. For every year
train only on earlier years. Divide gaps by their sum. Within group
and length use the first five earlier calls per type ordered by date
then source row. Calculate coordinate medians. Require at least
three types. Resolve ties by lexical label or earlier gap position.

## Primary, S02 and S782M

For each type choose its nearest other median in Euclidean distance.
Match each position to its mirror across the call, skipping the centre
and requiring the two reference coordinates to be within a factor
1.25. Among eligible positions select the largest absolute difference
between the type and neighbour coordinates. Predict smaller spread
there than at its mirror. Require five or more later calls of this
type in the test year. Measure the median absolute deviation from
the test median in each position over all those calls. Score 1 for
smaller, 0 for larger and 1/2 for ties. Compare with 1/2, the mean
score substituting each remaining label for the neighbour (exclude target and nearest), and choosing
the smaller training deviation in the selected pair (ties half).
Report an additional omission removing the most frequent evaluated
target type (number of evaluations, lexical tie).

## Challenges using the same earlier medians

1. S02 and S01. Following [#710](https://github.com/DenisSergeevitch/whales2human/pull/710),
test a direction of confusion rather than mere label conflicts.
For every pair with five test calls per label, predict more errors
for the type with larger mean training distance to its own median.
Classify the first five calls per type by nearest of the two medians.
Count equidistance as half. Score ordering as above, ties half.
The equal-spread null exchanges whole residual clouds between
the two centres with probability 1/2, giving expected accuracy 1/2
by symmetry if clouds are also reflected about their own centres.
Use reflected negative residuals when exchanging the clouds.
2. S02 and S782M. Following [#1014](https://github.com/DenisSergeevitch/whales2human/pull/1014),
compare which *pairs* are confused at opposite ends. Require at
least six clicks. Use first or last two raw intervals normalized
by their own sum in training and testing. Use the same five training rows to compute end-specific medians.
Among types with test
calls on both odd and even ranked distinct dates of the group and
length that year, require at least three types. For each pair use
its first call per type on odd dates for opening error and on
even dates for ending error. Score the fraction of tied-inclusive
pairwise orderings of these balanced errors that agree (ties half).
Use the exact mean over all permutations of type names at the ending.
It equals 1/2 since any two pairs can be exchanged by relabelling. Repeat swapping dates.

Average scores equally within each test year then across years.
A comparison requires ≥5 test years and ≥10 evaluations per
catalogue (group-length-years for the end comparison). Require
positive gain against each control in both named catalogues,
preserved after any test-year omission and for the primary after
dominant-type omission. A supported miss retires that prediction.
Low coverage is unresolved. Report paired year uncertainty, examples
and a second implementation. These are related exploratory forecasts,
no pooled significance claim. The challenges cannot rescue the primary.
