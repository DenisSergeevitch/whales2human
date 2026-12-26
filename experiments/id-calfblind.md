# Predicted types lose four correct names and add a pooled error

[Plan 49cbaea9f](id-calfblind-plan.md) · [Omissions](id-calfblind-summary.csv) · [Routing](id-calfblind-routing.csv) · [Code](id_calfblind.py)

A nearest-centroid type can route calls into the [#2333](https://github.com/DenisSergeevitch/whales2human/pull/2333)
shape rule without the query type, noise label or identity. **The
planned replacement criterion fails.** On 1,537 named queries the
routed rule loses four correct suggestions against supplied types.
It loses two to four through every one-day omission. Merging all
types of equal click count yields more hits and more errors.

| Query panel | Supplied type | Predicted type | No type |
|---|---:|---:|---:|
| All named, 1,537 |143 / 85 / 1309|139 / 85 / 1313|197 / 138 / 1202|
| First labelled day, 242 |0 / 11 / 231|0 / 11 / 231|0 / 13 / 229|
| Later without true type template, 211 |0 / 14 / 197|0 / 14 / 197|9 / 31 / 171|
| Later with true type template, 1,084 |143 / 60 / 881|139 / 60 / 885|188 / 94 / 802|
| Pooled 6070/6068, 160 |0 / 4 / 156|0 / 5 / 155|0 / 46 / 114|

Cells give correct / wrong / withheld. The middle three rows partition
named queries using supplied type for audit only. Neither pooled ID
is ever enrolled. All methods withhold on the nine earliest pooled
rows. For 2,415 zero-ID calls and four five-digit labels combined,
supplied, routed and merged methods issue 26, 18 and 40 suggestions
respectively. These have no scored correctness. The CSV's zero
error and hit entries for this unknown panel are placeholders.

## Where the errors moved

Among named calls, 1,192 share the predicted and supplied types and
all their decisions agree. For 229 disagreements, five hits and five
errors disappear while one hit and two errors appear. Routing 80
manual noise rows adds three errors. Four invalid queries and 32
non-noise calls without a route contribute no hits or errors. Of
the 85 named errors, 80 occur despite agreement on type. The 11
first-day errors exchange one lost suggestion for a new noise error.
The extra pooled error comes from a mismatch among 61 wrong routes.
Only 81 of 142 typed pooled calls get the supplied type.

For the 1,537 named queries, routing withholds on four timing or
duplicate failures, 33 missing routes, 598 galleries below two names
and 678 radius or tie failures. Supplied type has 479 small galleries
and merging leaves 216. Routing reduces pooled errors relative to
merging by 14–41 after each date omission. The hit difference on
named rows against merging ranges from −86 to +35, so coverage
comparisons also depend on the date.

## Scope and replay

All 4,116 Gero, Whitehead & Rendell [S24G](../SOURCES.md#s24g-identity-cues)
calls enter before query type is inspected. Centroids use only earlier
days and do not use pooled records. Scoring still assumes the supplied
unit and final click boundaries. The same Dominica Sperm Whale Project
recordings have been analyzed before, and retrospective labels cannot
establish a biological caller. A decisive test needs independent
encounters with externally assigned sources and boundaries.

Python 3.11 and openpyxl. The program checks supplied-type counts
against the local arrival audit (2ecb2b221). A second calculation
rebuilds history separately for each date and checks all acceptance
balls using squared distances.

```sh
python3 -IB experiments/id_calfblind.py ../inputs
git diff --exit-code -- 'experiments/id-calfblind-*.csv'
```
