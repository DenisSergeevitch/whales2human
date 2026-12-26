# Earlier company versus genetic similarity on a photographed return

2026-12-26 · @SeiOkami with Codex · [#3231](https://github.com/DenisSergeevitch/whales2human/pull/3231) · [T-2830](../../theories/current/neighbour-again.md) · [frozen plan](plan.md)

Earlier company picked a documented companion on **47.5%** of cases when index dates received equal weight, versus **30.0%** for nuclear-marker similarity. The difference was **+17.4 percentage points** with a 95% envelope of **−10.1 to +40.1**. All coverage floors passed. The direction remains unresolved under the registered decision rule.

| Photographed opportunity | Cases | Index dates / return dates | History only | Markers only | Both | Neither | History hits | Marker hits | Difference and 95% envelope |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Opposite predictions | 246 | 83 / 21 | 85 | 23 | 43 | 95 | 47.5% | 30.0% | +17.4 points [−10.1, +40.1] |
| Also all three photographed within one hour on each date | 68 | 31 / 13 | 12 | 7 | 16 | 33 | 50.4% | 46.4% | +4.0 points [−15.2, +25.0] |

The 246 cases span seven social units, eight index seasons and 24 distinct trios. The unit with the most cases supplied 133. Across single-unit removals the estimated difference was +12.7 to +20.6 points. Across single-season removals it was +0.6 to +22.1 points. Across single-return-date removals it was +4.2 to +21.7 points. Removing the most reused return date, which supplied 54 of 246 cases, reduced the difference to +4.2 points. The hour-window subset also had sign reversals after unit, season and return-date omissions.

## Coverage and probability forecasts

There were 376 retained photo dates (291 DAL, 85 AU). Of 3,663 eligible index candidates, 1,284 lacked three common earlier photo dates. The remaining 2,379 met the shared-locus requirement. Of these, 656 gave opposite predictions, 1,093 gave the same strict prediction and 630 had at least one tie. The first common photographed return within 251–800 days was found for 246, 402 and 153 of those groups, respectively. The full comparison used the resulting 801 cases on 109 index dates and 32 return dates.

| Photographed returns | Cases | Common baseline | History | Markers | Combined |
| --- | ---: | ---: | ---: | ---: | ---: |
| All eligible | 801 | 0.25713 | 0.26402 | 0.26817 | 0.27678 |
| Also all three photographed within one hour on each date | 285 | 0.27788 | 0.28464 | 0.28184 | 0.29501 |

The table reports Brier loss. The common baseline had the lowest observed loss on both sets. On all returns, marker loss minus history loss was +0.00415 [−0.01966, +0.02012]. History loss minus combined loss was −0.01277 [−0.02786, +0.00717]. The four forecasts underpredicted the documented match rate by 6.6 points on all returns and by about 21.7 points in the hour-window subset. These results evaluate the fixed probability rules on the photographed opportunities.

The marker rank is an independently measured proxy for relatedness. The analysis conditions on observing the trio again and scores documented clusters. Coverage, changes in who is photographed, age and shared activity can affect the comparison. The same whales and dates recur. A parallel [#3232](https://github.com/DenisSergeevitch/whales2human/pull/3232) examines a separate cross-year acoustic question with overlapping inputs. These results do not establish who produced or heard a coda. A stronger test needs dated photo follows with more distinct return encounters, more social units, measured photo effort and independently supported kinship.

## Replay

Inputs are the two CC0 workbooks credited and pinned in the plan. Use Python 3.11 or newer. The scorer reads the worksheet XML. The checker uses openpyxl 3.1.5 and reconstructs trios from intersections of individual photo dates and cluster lists. It agrees on every row in all 801 cases. A separate exact-fraction calculation on the matched case rows verified both hit shares and all four Brier losses. The primary and checker share the grouped uncertainty summary. There were no changes to the registered rule after scoring.

~~~sh
python -I -X utf8 experiments/recheck-dominica-company-marker-trios/score.py PHOTOS.xlsx GENETICS.xlsx --private-cases CASES.csv
python -I -X utf8 experiments/recheck-dominica-company-marker-trios/check.py PHOTOS.xlsx GENETICS.xlsx --compare-private-cases CASES.csv
~~~

Keep both workbooks and the case file outside the checkout. Both scripts verify input hashes and print aggregate results. Omit the last argument pair on each command to run without saving or comparing identifying case rows. The private file includes both outcomes for every scored case, including all misses.
