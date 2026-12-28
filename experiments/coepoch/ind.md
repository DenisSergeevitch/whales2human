# Independent recount of synchronized separation

Run `python3 -IB experiments/coepoch/ind.py` from the repository root with Python 3.10+ and the [pinned S-AEON objects](../recheck-company-identity/plan.md) available locally. Credit UNH, JASCO, NOAA NCEI, @abarsegov and @SeiOkami. The [recount](ind.py) uses #3130's alternative match enumeration and verified Git reader. It checks incident links before applying the [planned](ind-plan.md) timestamp intersections with decimal arithmetic.

The [track writer](https://github.com/DenisSergeevitch/whales2human/blob/8d2b836245a5619f098f2ba48526efda2dee8cf8/experiments/adeon/far.py#L188-L195) numbers tracks from zero. The [pace writer](https://github.com/DenisSergeevitch/whales2human/blob/8d2b836245a5619f098f2ba48526efda2dee8cf8/experiments/adeon/pace.py#L60-L80) preserves the index assigned before sorting and filtering. Within each station and table, all 7,558 pace rows matched zero-tilt tracks by recording and integer index with exact station-day, first and last seconds. No duplicate sample keys.

| Unit | Development | Spent test | Range after each test week omission |
|---|---:|---:|---:|
| Supported / eligible witnesses | 26/29 | 21/21 | 10–21, all supported |
| Supported / eligible pairs | 12/14 | 9/9 | 6–9, all supported |
| Supported / eligible recordings | 10/11 | 9/9 | 6–9, all supported |
| Supporting groups | 1 | 5 | 4–5 |
| Removed links | 48 | 42 | 20–42 |
| Remaining links | 148 | 365 | 319–365 |
| Remaining appearances | 106 | 260 | 226–260 |
| Remaining dates / group-dates | 41/41 | 99/105 | 93–99 / 99–105 |
| Remaining recorder-weeks | 24 | 56 | 55–56 |

The three unsupported development witnesses shared samples but lacked a consecutive triple. All 57 test omissions retained full witness support, even though one week contributed 11 of 21 witnesses. The samples come from overlapping tracking windows. Separation at three timestamps does not guarantee continuous separation or distinct animals. Independent synchronized sensors could test whether the same source generated both tracks.
