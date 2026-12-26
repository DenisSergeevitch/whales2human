# Earlier company and the latest neighbour on a photographed return

@SeiOkami with OpenAI Codex · 25 December 2026 · [#3031](https://github.com/DenisSergeevitch/whales2human/pull/3031) · [frozen plan](plan.md) · [parent T-2830](../../theories/current/neighbour-again.md)

**The choice is unresolved.** Where the latest photographed neighbour and the earlier favourite disagreed, earlier history picked a documented companion on **33.6%** of equal-date opportunities and the latest observation did so on **35.1%**. Earlier minus latest was **−1.5 percentage points** (95% envelope **−21.2 to +11.5**). The 157 cases span 62 index dates, 61 return dates, eight units and nine seasons, so they pass the planned coverage gate. The interval admits advantages for either rule.

## Coverage and comparison

From 376 source dates in the spent Dominica campaigns (291 DAL and 85 AU), there were 4,401 qualified focal/candidate-pair index opportunities. In 2,959 there was no exclusive latest neighbour, leaving 1,442. Among those, 462 had fewer than three earlier common observation dates, 216 had an earlier tie, 516 had agreement and 248 had disagreement. The first photographed trio return occurred within 14 days for 157 of the disagreements. The other 91 lacked an observable return in the horizon.

| Cases | Index dates | Return dates | Earlier only | Latest only | Both | Neither | Earlier hit share | Latest hit share | Earlier minus latest |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| All 157 | 62 | 61 | 28 | 22 | 20 | 87 | 33.6% | 35.1% | −1.5 points |
| Same published-unit roster, 71 | 32 | 32 | 13 | 5 | 12 | 41 | 34.5% | 32.3% | +2.2 points |
| Common 60-minute window, 55 | 32 | 32 | 9 | 7 | 12 | 27 | 40.4% | 43.2% | −2.9 points |

The four outcome columns count cases. The hit shares give each index date one vote, so a higher raw count of earlier-only matches can coexist with a lower date-weighted hit share. Neither pick shared a documented cluster with the focal whale in 87 cases, although all three whales were named that day. The dates of those misses are retained in the private replay output.

The unit bootstrap interval was −20.2 to +5.8 points. The season interval was −21.2 to +11.5. Leaving out unit F (98 cases on 33 index dates) gave −9.2 points. Leaving out 2005 (72 cases on 21 index dates) gave −8.9 points. F and 2005 had the greatest case weight for their respective groupings. Neither removal reversed the main sign. Across single-unit omissions the contrast ranged from −9.2 to +2.0 points. Across single-season omissions it ranged from −8.9 to +3.6. These checks resample or omit groups on the same date pool. Individuals and dates recur across cases.

The parent [#2830](https://github.com/DenisSergeevitch/whales2human/pull/2830) measured pooled forecast gains. Here, conditioning on disagreement and judging the earliest observed return still leaves wide uncertainty. A documented return does not identify a continuously observed encounter or establish that no unrecorded shared cluster occurred. No calls or listener behaviour were measured. A useful next test needs new timestamped photo follows with complete observation effort and positive identification at successive groupings.

## Repeat

Use the two CC0 workbooks named and hashed in the [plan](plan.md). The [primary implementation](score.py) reads XLSX XML with the standard library. The [independent check](check.py) uses openpyxl and direct searches over the three whales' common dates. It reconstructed every case and both coverage filters exactly, including all four outcome categories. Weighted contrasts matched within 2 × 10⁻¹⁶. There were no changes to the scoring rule after reading outcomes.

```sh
python -I experiments/recheck-photo-neighbour-history/score.py PHOTOS.xlsx FAMILIES.xlsx --private-cases cases.csv
python -I experiments/recheck-photo-neighbour-history/check.py PHOTOS.xlsx FAMILIES.xlsx --compare-private-cases cases.csv
```

Write `cases.csv` outside the public tree. With the two workbook arguments alone, either implementation prints aggregate counts. The reader supplies the two original local files. Both commands check SHA-256 before opening rows.
