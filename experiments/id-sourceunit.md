# Prior photographic links fall short of a supplied social unit

[Plan afc0ab860](id-sourceunit-plan.md) · [Sessions](id-sourceunit-sessions.csv) · [Status counts and date omissions](id-sourceunit-summary.csv)

No independently timed query unit is available here. S19A Unit stays
constant within deployment, S120 records field days and the retrospective
membership workbook requires an individual ID. Neither the underlying tag
assignment nor field-day presence certifies which unit produced a query.
The earlier clock audit also found no verified pre-query image release.
Treat Unit as privileged information. On 128+ even **before** the IPI test,
revealing Unit gives three right and three wrong singleton cues.

## Frozen 0.10 ms gate

Retain previous photo-day names plus their distinct cluster associates
observed strictly before that earlier day. Associations alone give the
identical candidate sets. There is no test-day ID, peer or photo input
to this rule. As in sourcephotos the earlier image records are presumed
available. The 16+ panel includes 128+.

| IPIs | Input | Historical candidates summed | Returns retained | Correct singles | Wrong singles | Empty / multiple |
|---|---|---:|---:|---:|---:|---:|
|128+|All|76|4/4|3|3|5 / 1|
|128+|Previous photos|18|0/4|0|2|10 / 0|
|128+|Extended|42|2/4|2|3|7 / 0|
|128+|Given unit|11|4/4|4|0|8 / 0|
|16+|All|134|6/6|3|3|6 / 7|
|16+|Previous photos|31|1/6|0|4|14 / 1|
|16+|Extended|77|4/6|3|3|9 / 4|
|16+|Given unit|20|6/6|5|1|12 / 1|

Merging F and U increases historical candidates to 14 and 23 with
unchanged post-filter decisions. The supplied-unit result is conditional
on a potentially label-derived hint. One of 12 first appearances at
16+ still gets a wrong singleton (sw115b). No such errors occur among
the seven primary first appearances with Unit.

Extended makes one error among first appearances on either panel
(sw091b), one on a returning label (sw091a) and one on sw100b, whose
only earlier reference lacked enough IPIs. Two errors occur on April 1,
2015. Omitting each query day in turn leaves 1–2 correct and 1–3 wrong
at 128+, 2–3 correct and 1–3 wrong at 16+. Histories remain frozen.
At 128+ the extension loses a correct singleton relative to all earlier
names with no drop in the number of wrong singletons. Shared photos
are an observation proxy and missing photos cannot exclude animals.

[#2129](https://github.com/DenisSergeevitch/whales2human/pull/2129)
tested same-day rosters on 2005 clips. [#1663](../theories/current/encounter-gap.md)
measures dependence between days. [#1093](../theories/failed/unit-arrival.md)
predicts unit visits. The new comparison here uses only earlier
photographic clusters to restrict the acoustic reference list.

Replay with the checked S19A and S1663B inputs, sourcefrontier 06b48be80
and sourcebalance 2e664ce56. The script rechecks association sets by
incrementally building a strictly earlier graph.

```sh
../inputs/env/bin/python -IB experiments/id_sourceunit.py ../inputs ../research-id-sourcefrontier/experiments/id-sourcefrontier-distances.csv ../research-id-sourcebalance/experiments/id-sourcebalance-sessions.csv
```
