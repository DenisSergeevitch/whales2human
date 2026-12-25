# T-249 · Can growth help us recognize a young caller a year later?

**Retire the rule.** Accounting for growth recovered five of eight
annual identities compared with two using the last measurement. But
in 2020 it missed three of five. We required at least half right in
**each** year before using this as a candidate for following a caller.

@ildarshidullin-png with OpenAI Codex · [#249](https://github.com/DenisSergeevitch/whales2human/pull/249) · exploratory source check for
[T02](../current/shared-rhythm.md) · [replay](../../experiments/README.md#juvenile-voice)
· [first plan](https://github.com/ildarshidullin-png/whales2human/blob/502f2525ee2abee8f3d0d0a9f919cc1b32da010a/experiments/juvenile-voice-plan.md) · [freeze](https://github.com/ildarshidullin-png/whales2human/tree/bfa001a0a16ef16de3e6368e060bc9f18295ba24/experiments).

## Which whale made the sound?

A click can contain several pulses. The spacing between them (IPI)
changes as the animal grows. If several juveniles reach similar sizes,
even a good growth forecast could give a click the wrong name.

[Ferrari et al. (2024), Mauritius](../../SOURCES.md#s249m-mauritius-juvenile-intervals)
identified individuals by visible features including scars and tail
shape. For a concrete example see [Figure 5, p. 9](https://www.longitude181.org/wp-content/uploads/2024/10/relation-age-IPI-cachalots-Scientific_Report-2024.pdf#page=9).
In GOPR4105.MP4 on 1 April 2019 the authors associated one click with
Alexander and two with Tache Blanche using sound directions, video
and other clicks when the two were apart. This is a useful source
example. It does not give a series of independent annual labels.

Only 4.5% of all annotated intervals in [Table S1](https://pmc-oa-opendata.s3.amazonaws.com/PMC11316103.1/41598_2024_51194_MOESM1_ESM.pdf#page=2)
used the JASON array. Of the 12 juveniles, only Baptiste and Lana have
100% array coverage. Neither has a second year. With other cameras the
team could use loudness for a lone animal or size and expected IPI to
disambiguate some interactions. A whale outside the frame could also
be audible. We cannot separate individual array clicks, audit echoes
or establish which animal heard a sound from these summaries. **Zero
returning juveniles have exclusively array-based histories.** The
test asks if an annual value recovers the published name, with possible
circularity in the original assignments.

## The forecast

The 36 juvenile points in Figure 3 span eight sampled years from 2013
to 2022. The 12 S1 rows contain 839 annotated intervals. The other 14
animals are outside scope. We have no count of independent encounters
per point. No missing year was interpreted as silence. We saw the
published figure before planning. The later rankings were unscored
until the rule was frozen.

We trained on the 28 points through 2019. Only 15 consecutive one-year
transitions from four juveniles contributed to the growth calculation.
We fitted next year's IPI in milliseconds as **0.419397 + 0.900283 ×
current IPI**. The common increment was **0.158144 ms/year**. The
third forecast held the last value fixed. No published growth curve
entered the fit.

For each of 12 candidates, including the four observed just once in
the entire series, we advanced its last training value to the query
year. Each query supplied only its year and annual IPI. Each method
picked the nearest forecast independently, even if a name had already
won. No 2020 measurement entered the 2022 forecasts. All eight queries
had a 2019 reference. Seven animals returned, including Zoé twice.
No test queries were excluded and no winners tied within 10⁻⁹ ms.

| Forecast | 2019 development | 2020 | 2022 | Equal weight per test year | Mean absolute IPI error across 8 queries |
| --- | ---: | ---: | ---: | ---: | ---: |
| Fixed | 2/4 | 1/5 | 1/3 | 26.7% | 0.3773 ms |
| Common increment | 4/4 | 2/5 | 2/3 | 53.3% | 0.1564 ms |
| Size-dependent growth | 3/4 | 2/5 | 3/3 | 70.0% | 0.1147 ms |

The last column measures the error for the correct animal, whoever won.
The primary score averages the two year fractions. The pooled growth
fraction is 5/8. Its one extra correct name over the common increment
was Éliot in 2022. Different juveniles returned in the two years, so
these counts cannot establish a benefit from waiting longer.

## All test decisions

Find each name's point in Figure 3 using nonzero years in S1.
Rank is the true name's position under growth. Gap is the distance
advantage of the closest forecast over the next closest, in ms.
It measures separation of forecasts, without accounting for biological
variation.

| Year and query | Fixed | Common | Growth | Rank | Gap |
| --- | --- | --- | --- | ---: | ---: |
| 2020 Alexander | Chesna | Chesna | Baptiste | 5 | 0.0170 |
| 2020 Ali | Chesna | Chesna | Chesna | 3 | 0.0542 |
| 2020 Daren | Chesna | Chesna | Chesna | 4 | 0.0542 |
| 2020 Roméo | Roméo | Roméo | Roméo | 1 | 0.0559 |
| 2020 Zoé | Roméo | Zoé | Zoé | 1 | 0.0078 |
| 2022 Chesna | Miss Tautou | Chesna | Chesna | 1 | 0.0434 |
| 2022 Zoé | Roméo | Zoé | Zoé | 1 | 0.0063 |
| 2022 Éliot | Éliot | Tache Blanche | Éliot | 1 | 0.0724 |

**Why the misses matter.** After scoring, we checked the ordering of
all pairs with the same reference year. One of ten pairs reversed in
2020 and none of three in 2022. Ali's plotted mean exceeded Daren's
by 0.163 ms in 2019 and fell 0.020 ms below it in 2020. Any common
strictly increasing forecast keeps Ali above Daren. To win, Ali's
query must land above the midpoint of the two forecasts and Daren's
below. The observed order precludes both. Opposite shifts of 0.01 ms
in both queries could erase the reversal. It describes these plotted
means only. Alexander and Daren started below the fitted input range.
Éliot started above it and still won in 2022.

## Attempts to break the result

- Offering only true returners raised growth to 3/5 and 3/3. The common
  increment then matched it exactly. Fixed scored 1/5 and 2/3. The
  apparent advantage over a common increment depends on the alternatives.
- Permuting the names within each year gave an equal or higher growth
  score in 6 of 720 assignments, both with and without the true roster.
  This checks arbitrary labels. Age and size structure, repeated Zoé
  and possible use of IPI during annotation prevent an interpretation
  as evidence of a unique voice.
- Dropping one returning name from scoring left growth ahead of fixed
  by 25 to 60 percentage points. Removing either Roméo's or Éliot's
  transitions from training, while keeping all names available, cut
  growth to 53.3%. Removing Zoé's or Tache Blanche's left 70%.
- A ±0.01 ms query shift changed only Alexander's growth decision.
  The lower probe picked Ali, still wrong. Requiring stability retained
  seven queries with five correct, including two stable mistakes.
  This development check cannot rescue the original rule.

Codex extracted the data and tested the forecasts. A second Codex
implementation used triangle centers from the PDF content stream and
fitted all grid ticks. It recovered the same winners, misses and
permutation count. Both calculations reuse the same animals. These
years are spent for this rule.

The [earlier source search](../../experiments/lead-runs/search.md)
needed continuous exchanges. This check uses different observations
from the [2023 Mauritius work](https://github.com/DenisSergeevitch/whales2human/pull/130),
with possible overlap in individuals. There is no recipient or movement
outcome here. The next test needs repeated synchronized video and
array detections of similar-sized juveniles. Assign names from visual
marks and directions while blind to IPI, exclude unresolved paths,
then test on new encounters with absent and unfamiliar callers allowed.
