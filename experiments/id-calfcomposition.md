# Predicted types add 87 hits and 34 errors over peer counts alone

[Plan a8e9eb59a](id-calfcomposition-plan.md) · [Day and unit counts](id-calfcomposition-days.csv) · [Omissions and support](id-calfcomposition-summary.csv) · [Code](id_calfcomposition.py)

Splitting the peer click-count distribution by predicted type raises
equal-day unit accuracy from 27.51% to 38.26%. On 1,537 named queries
it increases correct suggestions from 38 to 125, but also mistakes
from 49 to 83. **The planned no-extra-errors criterion fails.**
Changing only the unit representation leaves the downstream type
and name model identical for every query.

| Unit input | Equal-day accuracy | Correct units | All offers | Named hits / errors | Unscored |
|---|---:|---:|---:|---:|---:|
| Query count |21.66%|840|292|77 / 92|123|
| Query count and predicted type |37.10%|1217|483|101 / 130|252|
| Peer counts |27.51%|980|201|38 / 49|114|
| Peer counts and predicted types |38.26%|1163|315|125 / 83|107|
| Global name roster |—|—|403|65 / 111|219|

All 4,116 queries enter. The four unit rules give zero offers on
160 pooled 6070/6068 calls, while global gives eight wrong names.
The full peer rule gets only 12 pooled units right. Its 315 offers
leave 3,801 abstentions. In 2,707 cases there are fewer than two
name candidates. Peer counts alone leave 3,034 such cases.
On 242 first-day named queries, peer types yield 13 errors versus
five using peer counts, and query types give 23 versus seven using
query count alone.

## Where the difference comes from

* Of 2,777 five-click queries, splitting peer counts by predicted
  type changes the unit choice on 1,960. Named hits rise from six
  to 89 and errors from 31 to 61. This accounts for 83 of 87 extra
  hits and 30 of 34 extra errors.
* By named unit the added hits / errors are F +13 / +22, J +31 / +2,
  U +43 / +10. On eight mixed dates the totals change from 7 / 4
  to 27 / 15. Added hit and error counts remain positive under every
  omission of one day (+59–89 / +17–46) or unit (+44–87 / +12–34).
* Compared with the query count alone, peer counts raise equal-day
  unit accuracy but lose 39 hits and avoid 43 errors. Both planned
  comparisons therefore fail at least one condition.
* With predicted type available, the query alone actually gets more
  unit rows right than the peer batch. Its equal-day accuracy trails
  by 1.16 points, reversing slightly without March 18, 2010. The
  peer batch gives 24 more correct names with 47 fewer mistakes,
  including 21 of those extra hits in U.

The batch can use later calls. Splitting count bins also changes
distance geometry. Type frequency can reflect sampling and multiple
calls by one source. The reused catalogue does not establish who
called. A further control could permute predicted type within count
while retaining each day's counts and reference availability.

## Replay

Use the Gero, Whitehead & Rendell [S24G](../SOURCES.md#s24g-identity-cues)
workbook. Earlier days alone train every prediction. Both count-only
choices are checked independently against dense vectors and the
original and global totals against local calfcontext (7a6e7225b).
The CSV column changed_unit compares each route to peer types.
Global has no route. Its unit metrics are inapplicable.

```sh
python3 -IB experiments/id_calfcomposition.py ../inputs
git diff --exit-code -- 'experiments/id-calfcomposition-*.csv'
```
