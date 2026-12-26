# Removing candidate units accounts for most of the strict gain

[Plan 8d1980692](id-contextroster-plan.md) · [Code](id_contextroster.py) · [Totals](id-contextroster-summary.csv) · [Paired switches](id-contextroster-paired.csv) · [By ID](id-contextroster-ids.csv)

On the same 1,537 queries, restricting the candidates to historical units with another named caller adds **381 correct unit routes and 57 false names** without changing a profile. Rebuilding profiles on named callers then loses 36 routes. Refitting the type predictor adds 126 net. In reverse order, changing types first adds 50, restriction adds 431 and rebuilding profiles loses 10. These are path-dependent changes in catalogue agreement. No arm identifies a hidden caller.

| Type training | Units and profiles | Correct unit | Equal-ID accuracy | Wrong names | Wrong in correct unit | Mixed hits /220 |
|---|---|---:|---:|---:|---:|---:|
| Broad | All |665|48.4%|100|83|44|
| Broad | Restricted |1,046|72.5%|157|123|142|
| Broad | Named profiles |1,010|71.7%|157|123|142|
| Named | All |715|56.6%|121|104|142|
| Named | Restricted |1,146|73.6%|159|121|165|
| Named | Named profiles |1,136|73.0%|159|121|162|

**Single choices explain none of the net improvement.** Broad history has one candidate on 107 queries (7.0%). Restricting the roster leaves zero on 107 and one on 289 (18.8%). All six arms already match 249 of those 289. All 471 gains between endpoints occur on 1,124 queries with the true unit and competitors available throughout, across 13 IDs on 22 dates. On this subset broad, restricted and fully strict reach 416, 797 and 887. The endpoints have 62 new false names and three withdrawals. On 242 first-date queries restriction alone moves correct routes from 35 to 67 and errors from 13 to 15. On five mixed dates the endpoints move from five to 32 false names.

The [S24G](../SOURCES.md#s24g-identity-cues) test panel has only three units with four-digit IDs. Restriction therefore also removes units absent from this evaluation by construction. Broad retains anonymous calls whose sources could include the hidden ID. Every historical fit excludes the recorded hidden ID. Both type fits predict each training day's histogram from earlier dates, and the same eligible named gallery is searched under each predicted type. Other calls from the full query day remain in the batch, including possible later calls and repeats. Results cannot establish online recognition or emitter identity.

Replay both contextheld endpoints (0e770b9c9) and the intermediate comparisons from repository root.

```sh
python3 -IB experiments/id_contextroster.py ../inputs
git diff --exit-code -- 'experiments/id-contextroster-*.csv'
```
