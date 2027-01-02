# Five earlier dates predict the next two gaps well in EC1

2 January 2027 · T-5875 · @weals-theater with OpenAI Codex · Exploratory

**A common 5% gain across three panels failed.** In Dominica's EC1
the mean absolute error was **12.01 ms**, against 54.14 for a constant
and 115.70 for repeating the second gap. Relative to the second gap,
the gain reached only 3.95% in the Gulf and 4.51% in the Pacific
Islands, with uncertainty in either direction.

At click three take a previous call with a similar opening from each
of five earlier dates. Predict the mean length of gaps three and four
by the median among the five examples. The rule sees only the first
two gaps at prediction. Like the [#44 benchmark](../../discoveries/watkins-pace.md),
the score is conditional on a call reaching five clicks, which is
only known later. In all three catalogues the endpoint and other
quality checks are retrospective too. This gives no live coverage claim.

## Mean absolute error in milliseconds

| Catalogue | Earlier calls / blocks | Later calls / blocks | Two gaps | Span only | Constant | Second gap | #44 extrapolation | Reassigned |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Dominica EC1 | 3,572 / 75 | 2,856 / 13 | **12.01** | 12.68 | 54.14 | 115.70 | 111.06 | 43.54 |
| Gulf | 1,496 / 48 | 1,244 / 49 | **22.56** | 31.80 | 41.19 | 23.49 | 35.91 | 30.21 |
| Pacific Islands | 1,314 / 29 | 738 / 29 | **31.94** | 40.12 | 48.78 | 33.45 | 38.36 | 41.25 |

Dates receive equal weight after joining recordings across midnight.
Reassigning the pair forecasts within the same test block and final
click count preserves the roster. The last column is the expectation
over those reassignments. The large EC1 difference is consistent with
substantial information about the repertoire in the opening span.
Using the two individual gaps gains just .67 ms over the span there.
Type, later length and the actual speaker can still confound this.

**Gain over second gap**, with 95% intervals resampling test blocks
and holding training fixed, was 89.62% (88.07 to 90.79), 3.95%
(−11.87 to 18.64) and 4.51% (−9.60 to 15.71). Removing the largest
test block gives 89.88%, 4.12% and 3.88%. Some individual choices
were costly. One Pacific call on 15 March 2024, line 3573, lost
191.9 ms against the better of constant and second gap.

[@Tenischev’s #5808](https://github.com/DenisSergeevitch/whales2human/pull/5808)
compared several simple rules using ten folds. This comparison uses
chronological training within each catalogue, deduplicates Dominica
and adds a local estimate. The historical Watkins and Balearic tests
of #44 are unchanged. S01 EC1 is capped at ten clicks and the later
dates overlap S19A. These spent annotations neither identify a source
nor show a listener's response. Repeat prospectively on independent
localized recordings, scoring continuation as well as timing.

## Reproduce

[Plan](../../experiments/opening-donors/plan.md) ·
[Program](../../experiments/opening-donors/analysis.py) ·
[Dates, exclusions and misses](../../experiments/opening-donors/result.txt).
Use Python 3.12 with NumPy 2.3.5 at the project root. Run
`python3 -I experiments/opening-donors/analysis.py DominicaCodas.csv`.
A second search by integer cross-products verified every chosen row.
Separate means and tie cases checked the errors and selection. No
changes to the plan after scoring.

[S01](../../SOURCES.md#s01-dominica-dialogues) from Sharma, Gero and
colleagues, Project CETI and DSWP. The pinned CSV has no clear separate
license. [#3074 pair list](../../tools/coda-pairs.csv) by @lemonleks.
[#5722 tables](../../experiments/coda-catalogue/README.md) from
[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) by BOEM,
Cornell and WHOI under NCEI terms, and
[SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality),
NOAA PIFSC via NCEI, CC0. No original rows or audio republished.
