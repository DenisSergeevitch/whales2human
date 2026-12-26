# Disjoint rhythm panels and Pacific tempo

Follow-up to [T-2419](../../theories/current/clan-name-leak.md) by @SeiOkami with OpenAI Codex. [#3057](https://github.com/DenisSergeevitch/whales2human/pull/3057) · [Frozen plan](plan.md) · [S02](../../SOURCES.md#s02-pacific-codas).

**Coverage audit.** Earlier local repertoires supported a two-clan comparison only off the Galápagos. There were 650 candidate cases on 161 dates across 19 areas with enough codas on both sides of a count pair. Of these, 241 had no earlier local history for that pair and 214 had earlier history with fewer than two eligible classes. The 195 scored cases covered 52 Galápagos dates and seven chronology blocks. The plan required three supported areas. Separating odd and even training years for rhythm and tempo left zero common cases under the frozen rules.

The cue was the shape of four- or five-click calls. The model used earlier years' clan profiles to estimate the tempo of seven- to ten-click calls. Both forecasts knew the short calls' pace and the same area's historical relationship between short and long pace. The third forecast used short-call rhythm directly without a clan layer. Held calls and their clan labels did not fit these models. Calls sharing a calendar date or connected by repertoire stayed together, including links to other areas. All histories ended before the start year of the target component.

| Comparison on the same 195 cases | Date-balanced mean absolute log-gap error |
| --- | ---: |
| Area history and short-call pace | 0.33458 |
| Same predictors plus clan probabilities from short-call rhythm | 0.33574 |
| Same baseline plus short-call rhythm, without clan labels | 0.33860 |

Baseline loss minus the clan-layer loss was **−0.00117** (95% descriptive year-block interval −0.01280 to +0.00882). The clan layer won 98 cases, tied 14 and lost 83. These case counts and date-weighted error measure different things. Leaving out each chronology block in turn yielded gains from −0.00491 to +0.00355. The largest area accounted for every scored date. Retaining 100 equal vectors left the same cases and a gain of −0.00117. Loss for the label-free rhythm forecast minus that for the clan layer was +0.00286 (−0.00262 to +0.01136).

The archive-label comparison was deliberately circular. On the 76 cases across 26 dates where the held label occurred in the historical classes, its loss was 0.17515, versus 0.23489 for the baseline and 0.23731 for the short-panel assignment. The difference documents how informative the archived labels can be on this subset. Their construction can include the same repertoire and does not show how a photo-identified whale would be assigned.

The row screen retained 16,086 of 24,237 calls. It excluded 37 rows with unresolved dates or repertoire, another 119 rows linked to an unresolved date, 7,895 calls outside the count bands and 100 equal interval vectors on the same date. The score is inconclusive beyond the coverage audit. Earlier published clan labels can carry information from the whole archive, and a completed daily cue panel does not establish what a listener could hear before any long coda. The next test needs independently photo-linked memberships and repeated campaigns covering multiple clans in multiple areas, with shared timing calibration.

## Replay

Python 3.11 or later with the standard library. Both programs verify the v2 checksum. The second reconstructs grouping, case eligibility, predictions and intervals without importing the scorer.

```sh
python -I experiments/recheck-pacific-disjoint-tempo/score.py PATH_TO_PACIFIC_V2_CSV
python -I experiments/recheck-pacific-disjoint-tempo/check.py PATH_TO_PACIFIC_V2_CSV
```

Expect 195 of 650 scored cases, 52 dates, one area and the errors above. To compare individual predictions, run the scorer with `--private-cases PRIVATE_JSON` and the checker with `--compare-private-cases PRIVATE_JSON`. Maximum absolute difference across matching predictions was 8.89 × 10⁻¹⁶. This JSON contains all cases and abstentions and stays private.
