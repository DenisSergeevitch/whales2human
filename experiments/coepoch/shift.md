# The bearing check also passes with staggered windows

Zero offset tied every placebo on common starts. The [planned](shift-plan.md) prediction of a synchronous advantage failed. All nine spent test company pairs have sustained separation at aligned centres. Slow motion and selection for different overall bearings remain plausible explanations for why the same criterion also passes at offsets.

## What a point measures

The pinned [AEON protocol](https://github.com/DenisSergeevitch/whales2human/blob/8d2b836245a5619f098f2ba48526efda2dee8cf8/experiments/aeon/again-plan.md#L25) uses [60-second windows every 30 seconds](https://github.com/DenisSergeevitch/whales2human/blob/8d2b836245a5619f098f2ba48526efda2dee8cf8/experiments/adeon/far.py#L23-L24).
[Tracking](https://github.com/DenisSergeevitch/whales2human/blob/8d2b836245a5619f098f2ba48526efda2dee8cf8/experiments/adeon/far.py#L55-L84) assigns the median angular offset within a qualifying beam to the centre of each window. It joins observations less than 3° apart up to 60 seconds apart and requires five windows. Missing centres stay empty. The [flat calibration variant](https://github.com/DenisSergeevitch/whales2human/blob/8d2b836245a5619f098f2ba48526efda2dee8cf8/experiments/aeon/flat.py#L75-L79) also calls the same builder. The [export](https://github.com/DenisSergeevitch/whales2human/blob/8d2b836245a5619f098f2ba48526efda2dee8cf8/experiments/adeon/far.py#L186-L194) rounds bearings to 0.01°. There is no interpolation. Adjacent summaries can reuse clicks over half their windows. Three centres span 120 seconds of windows and supply dependent evidence. Even aligned windows need not contain simultaneous clicks.

## Coverage explains the changes

The higher indexed track is evaluated d seconds later than the lower. Each cell gives pairs with any passing triple and, after the slash, pairs passing on identical starts under **both** conditions. Every pair with a complete triple passed somewhere in that condition. Every pair with common starts passed in both restricted searches, possibly at different starts.

| d (s) | Test (9 pairs) | Development (14 pairs) |
|---:|---:|---:|
| −60 | 7 / 7 | 9 / 7 |
| −30 | 8 / 8 | 11 / 10 |
| 0 | 9 / 9 | 12 / 12 |
| +30 | 9 / 9 | 12 / 10 |
| +60 | 9 / 9 | 13 / 8 |

The nine test recordings contribute 21 witnesses. Their unrestricted pass counts in table order are 14, 18, 21, 21, 21. Development has 11 recordings and 29 witnesses. Index order can reflect track starts because the linker processes windows chronologically. Offsets share data and do not provide independent trials or identify animals. A stronger check needs independent click times within the windows.

Run `python3 -IB experiments/coepoch/shift.py` from the repository root with the [#3130 pinned inputs and credits](../recheck-company-identity/plan.md) available in Git. S-AEON recordings by UNH and JASCO, archived by NOAA NCEI, tables by @abarsegov and contributors. In [aggregates](shift.csv), available means complete, pass uses any start, common and matched restrict to starts shared with zero within each pair. A recording counts if any pair qualifies. Lost and gained are relative to zero.
