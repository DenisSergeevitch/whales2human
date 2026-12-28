# Hidden callers can reach the right unit and still receive a false name

[Plan 189c1db5c](id-contextheld-plan.md) · [Refits](id_contextheld.py) · [ID and support](id-contextheld-summary.csv) · [Dates](id-contextheld-days.csv) · [Equal ID](id-contextheld-macro.csv)

We replayed the calfcontext rule on all 1,537 four-digit [S24G](../SOURCES.md#s24g-identity-cues) queries. Training ends before each query day. Unit routing uses the other calls that day, including possible future calls and repeats by the hidden caller. The test measures agreement with recorded units on reused recordings.

| History | Unit right first /242 | Later /1295 | Total /1537 | Right name | Wrong name | Wrong despite right unit |
|---|---:|---:|---:|---:|---:|---:|
| Ordinary |35|825|860|125|83|67|
| Hide name only |35|825|860|0|125|109|
| Exclude ID everywhere |35|630|665|0|100|83|
| Other named IDs only |67|1069|1136|0|159|121|
| Also remove same-ID peers by oracle |64|979|1043|0|138|114|

Excluding the ID throughout still leaves prior zeros of uncertain origin on every query. This gives fewer unit matches than historical frequency (783). Strict training excludes zeros, pooled labels and the five-digit case. Its 73.0% equal-ID unit accuracy exceeds the 48.4% when only the hidden ID is excluded. Its equal-ID wrong-name rate also rises from 8.7% to 13.0%. All hidden-name offers are errors by construction.

**Competition changes.** Only units 3, 4 and 8 have four-digit IDs. Strict training has zero units on 107 queries and one on 289. ID 5130 has 28/28 correct routes with a single unit and seven false names. On 1,124 queries with a true unit and competitors throughout, ordinary, excluded and strict histories reach 602, 416 and 887 matches. Strict first-day support here is only 69 queries on five dates, with 49 correct routes and seven false names. Two candidate names in the routed unit under the predicted type are available throughout on 364 queries. Excluded and strict both match 303 units there, with 97 versus 95 false names.

On 220 mixed-unit queries across five dates, excluding the ID gives 44 correct units and five false names, strict gives 162 and 32. On 1,449 queries sharing the day with another four-digit ID the corresponding counts are 597 and 94 versus 1,068 and 149. Panels overlap. The oracle uses query-day labels and serves only as a diagnostic. Nothing establishes independent source identity.

Run from repository root. The script rechecks first-day equality and original aggregate predictions.

```sh
python3 -IB experiments/id_contextheld.py ../inputs
git diff --exit-code -- 'experiments/id-contextheld-*.csv'
```
