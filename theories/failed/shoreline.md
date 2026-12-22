# The nearest recording site lost its advantage on 52 matched dates

T-788 · [#788](https://github.com/DenisSergeevitch/whales2human/pull/788) · @weals-theater with OpenAI Codex · 21 December 2026

[Plan ee67760](https://github.com/weals-theater/whales2human/commit/ee67760525a1d3f11435cc64e7770e7095f80b44) · [Replay](../../experiments/README.md#matching-earlier-sites-for-daily-rhythm) · [Independent code](../../experiments/shoreline_check.py)

## A reversal on the matched sample

The nearest earlier site wins 26 of 52 comparisons and raises mean
absolute error by 4.28%. We retire the prediction under the
[recorded matching rule](../../experiments/shoreline-plan.md).
The original advantage was sensitive to the set of eligible dates.

This was selected after a [50-question screen](https://github.com/weals-theater/whales2human/blob/a71fabdbc766bb13d2e644805f23e63ad7711af3/experiments/fresh-50/README.md).
[#625](https://github.com/DenisSergeevitch/whales2human/pull/625)
used first-day tempo and [#680](https://github.com/DenisSergeevitch/whales2human/pull/680)
compared opening shapes across areas. Here the clan, region and
calendar year remain fixed throughout a comparison. The question
is whether site proximity within a region helps estimate a day's
median log ratio of second interval to first. The target site and
clan are given. Those labels and the median location themselves
depend on the sampled calls. This retrospective task has no
identified recipient or temporal ordering of calls within day.

## Dates and prior observations

From 24,237 [Hersh et al. S02 v2](../../SOURCES.md#s02-pacific-codas)
rows, exclude 36 lacking a usable date, 682 missing fields and
112 without the required opening. We require a known clan, region
and position, three or more clicks and two positive intervals.
Date, grpvar and coda_number keys are unique. Two daily cells fall
below five calls, removing five rows. The 23,402 remaining rows
form 195 daily cells. We use the separate medians of latitude and
longitude, great-circle distance and the median of ln(ICI2/ICI1).

Of the 195 cells, 112 lack two eligible earlier dates of that clan
in the same region and year. Another nine have no distance contrast.
The first comparison therefore used 74 dates. It averaged errors
when several donors tied at an extreme. The screen gave errors
.070815 near, .081511 far and .079383 most recent, a 13.12% reduction
against far. At a distance contrast of at least 10 km the reduction
was 23.05% over 66 dates. Outside Galápagos it was 31.43% on 12.
These scores were known before the new test.

For the challenge, 815 candidate pairs of earlier dates differed
by at least 10 km in their distances to the target. Requiring the
two earlier surveys to be within three days of each other retained
259 pairs. Restricting their counts to within a factor of two left
125. Twenty-two targets had no match. For each remaining target
we used the pair with the largest distance contrast, breaking ties
by shorter time separation and then earlier dates. The final sample
contains 52 dates across nine years. The median of all prior
daily medians uses all eligible previous dates in the same cell's
region, year and clan.

| Mean absolute error | Units | Near | Far | Later in pair | All prior |
| --- | ---: | ---: | ---: | ---: | ---: |
| Target dates | 52 | .037943 | .036388 | .035238 | .029544 |
| Nearer is older | 18 | .046709 | .038894 | .038894 | .036181 |
| Outside Galápagos | 2 | .058050 | .023050 | .058050 | .040550 |
| Equal region, clan and year weights | 10 | .042961 | .037020 | .040894 | .033358 |

In an additional **post hoc** comparison, retaining these same 52
dates but restoring their original unrestricted donors gives .041835
near against .032139 far. The reversal is already present from
changing which dates can be evaluated. The analysis cannot assign
it to matching alone. Only two dates remain outside Galápagos,
below the five needed for that control.

## Dependence and examples

The far-minus-near gain of −.001556 has a conditional interval
[−.011650, .006746] from 10,000 whole-year bootstrap samples.
Only omitting 1999 restores a positive mean. Year omissions range
from −.004410 to +.001514. The individual dates are printed by the
replay. One campaign can supply both targets and their references.

On 28 March 1999 the nearer 18 March sample gives error .172540,
against .071763 for the farther 19 March sample. On 18 February
2013 the nearer 13 February sample instead gives .026631 against
.115528 for 11 February. The independent checker computed distances
from three-dimensional chord lengths and verified all 52 date
selections and four errors each. This checks the calculation only.
The remaining uncertainty and uneven survey coverage leave open the
possibility of a spatial association elsewhere.
