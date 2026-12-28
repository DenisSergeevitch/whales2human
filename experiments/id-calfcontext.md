# Other calls on the day recover 60 additional catalogue hits

[Plan a6cbbb712](id-calfcontext-plan.md) · [Daily counts](id-calfcontext-days.csv) · [Omissions](id-calfcontext-summary.csv) · [Code](id_calfcontext.py)

**The planned batch comparison passes on reused recordings.**
With no query-day unit, type or name supplied, the other calls'
click counts and predicted types give 125 correct and 83 wrong names
on 1,537 named queries. Searching the full roster without unit
gives 65 and 111. Across 78 single-date omissions the gain remains
39–65 hits with 13–40 fewer errors. This analysis uses the whole
day, including calls that could follow the query.

| Unit input | Equal-day unit accuracy | Unit hits / 4116 | Named hits / errors | First-day errors | Pooled errors | All offers |
|---|---:|---:|---:|---:|---:|---:|
| Other calls |38.26%|1163|125 / 83|13|0|315|
| Most frequent prior unit |29.68%|1043|57 / 91|17|5|323|
| Largest unit last day |34.59%|1220|65 / 91|14|5|265|
| Unit supplied |100%|4116|139 / 85|11|5|247|
| Global roster |—|—|65 / 111|20|8|403|

The equal-day advantage over the last-day rule is 2.42–5.01
percentage points under omissions, and 7.40–9.99 against historical
frequency. **The last-day rule gets more individual rows right.**
The context model predicts 4,107 units, with nine abstentions. It
gets 860 of 1,537 named-query units right. Of its 315 total name
suggestions, 107 lack eligible single or pooled truth. Within named
queries, 208 get suggestions, 838 lack two candidates, 454 fail the
distance or tie check and 37 have invalid timing or no type route.

## Mixed days and unsupported groups

* Eight dates have multiple units. Context gets 279/687 unit labels
  right, versus 50 and 28 for frequency and last day. Among 220
  named calls on five such dates, context gives 27 correct and 15
  wrong names, versus 11 and 12 globally. Twenty of those 27 correct
  suggestions come from February 11, 2010. The mixed subset alone
  does not show fewer errors.
* For 372 queries on nine dates whose unit lacks prior examples,
  context assigns 363 wrong units and withholds nine. It issues
  16 names, one scored error and 15 without eligible truth.
* None of the 160 pooled 6070/6068 cases receives a name. The model
  gets just 12 units right, all on March 3, 2010. It lacks competitors
  in 141 cases and rejects 19 on distance or ties. All 115 on March 4
  get the wrong unit and too few candidates. Zero suggestions here
  cannot establish reliable rejection of unseen individuals.

## Scope and replay

From Gero, Whitehead & Rendell [S24G](../SOURCES.md#s24g-identity-cues),
all 4,116 calls enter the evaluation. Each other valid call contributes
its click count and predicted type or a missing-route token. Its type
prediction uses only prior days. The current query and all exact
same-day gap duplicates are absent from its histogram. Historical
unit profiles average prior unit-day distributions. Mixed held days
stay together. Every query has at least one usable peer. The code
rebuilds each histogram by explicit exclusion and checks the chosen
unit against a dense-vector implementation. It also reproduces both
local calfunit (1ecbcd7b3) baselines.

These are reused Dominica Sperm Whale Project catalogue labels.
Date composition can reflect sampling, repeated individuals and
recording conditions. No independently identified emitter, encounter
grouping within the day or real-time cues are established. A decisive
follow-up needs timestamped independent encounters with externally
assigned unit membership, using only calls completed before the query.

```sh
python3 -IB experiments/id_calfcontext.py ../inputs
git diff --exit-code -- 'experiments/id-calfcontext-*.csv'
```
