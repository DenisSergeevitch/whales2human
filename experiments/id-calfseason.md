# The peer hit advantage over a single query disappears across seasons

[Plan 7d6fd1eaf](id-calfseason-plan.md) · [Dates and labels](id-calfseason-dates.csv) · [Support and omissions](id-calfseason-summary.csv) · [Code](id_calfseason.py)

Freezing all models before each year gives **66 correct names for
both peer and query-only routing**. Peer makes 49 named errors
versus 106. The criterion requiring more hits fails. With daily
updates peer leads 95 to 71. These comparisons use the same 3,696
calls on 62 dates in 2007–10, including 1,181 named calls on 24
dates. In 2005 the frozen model has no history for any of 420 calls.
There are no 2006 data.

| Route | Schedule | All offers | Named correct / wrong | Pooled wrong | Unscored |
|---|---|---:|---:|---:|---:|
| Other calls on day | Frozen |246|66 / 49|1|130|
| Other calls on day | Daily |265|95 / 63|0|107|
| Query alone | Frozen |572|66 / 106|2|398|
| Query alone | Daily |433|71 / 110|0|252|
| Global roster | Frozen |431|35 / 116|40|240|
| Global roster | Daily |353|35 / 91|8|219|
| Supplied unit | Frozen |153|81 / 44|7|21|
| Supplied unit | Daily |197|109 / 65|5|18|

The frozen peer advantage over global also reverses without 2010
(14 versus 17 correct). Omitting 2009 leaves 55 peer hits versus
60 for query alone. Omitting 2010 instead gives 14 versus nine.
The four test years contain 1, 16, 8 and 37 dates respectively.

## Which queries are comparable?

The historical unit is missing for 1,121 frozen queries versus 201
daily. On named queries these counts are 61 versus 48. A prior
eligible record of the name is absent for 168 versus 117.
Peer routing yields two candidates on 527 named queries frozen and
510 daily. Counts alone hide changes in which queries qualify.

| Shared support for both schedules | Calls | Frozen peer hits / errors | Daily peer hits / errors |
|---|---:|---:|---:|
| Two peer candidates |1083|64 / 42|93 / 58|
| Also true name in both peer galleries |335|64 / 20|64 / 28|
| Two candidates under all four routes |490|42 / 26|74 / 46|
| Also true name in all eight galleries |245|35 / 9|38 / 21|

Errors above count wrong named offers. The two candidate-only rows
also have one frozen pooled error each. The 245 strict calls span
12 dates. With true names available, unit-specific methods must
have routed to the right unit. Those subsets diagnose availability
after scoring and cannot serve as prospective selection rules.

## Dependence on a few records

On May 4, 2008 the frozen model lacks 5979 across all 34 of that
label's queries. Daily training gets 28 correct. This one name-day
accounts for 28 of the net 29 additional daily peer hits. Even the
frozen result relies heavily on 5562, contributing 42 of 66 hits
including 20 each on January 24 and February 11, 2010.

These are reused, unordered daily batches from Gero, Whitehead &
Rendell [S24G](../SOURCES.md#s24g-identity-cues). Earlier years fit
the frozen type, unit and name models. Each held day's peers can
include later calls. No identity validation follows. A decisive
test needs multiple returning names enrolled before the season
and independently assigned new and returning callers.

## Replay

The script checks daily totals against local e2a7e1447 and 1ecbcd7b3,
checks first-day snapshot agreement and rebuilds each frozen name
template from earlier-year rows. CSV support codes common and truth
use method-specific intersections. Every and every_truth require
all four methods. Later denotes 2007–10.

```sh
python3 -IB experiments/id_calfseason.py ../inputs
git diff --exit-code -- 'experiments/id-calfseason-*.csv'
```
