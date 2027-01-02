# The timing screen retains the reference but pulses rarely rescue it

The [independent replay](preind-plan.md) found the reference among the candidates for all 642 directed queries. There were 191 singletons, including every sw078 query. Four dates contributed 451 ambiguous queries.

| Rule | Correct | Wrong | Held | Calls after deletion |
|---|---:|---:|---:|---:|
| Timing |422|29|0|450|
| Pulse |223|197|31|423|
| Agreement |210|4|237|206|
| Gated timing |400|4|47|28|
| Gated pulse |23|11|417|12|
| Gated agreement |23|0|428|2|

Ungated pulse alone gained 13 correct choices over timing, all on sw090, and lost 212. Timing retained more correct and fewer wrong decisions after every omission. Gated agreement reached 10% correct coverage on only two of four contributing dates. Both substitute calls occurred on sw091.

| Held date | Training queries | Strict time cutoff (ms) | Strict pulse cutoff (ticks) | Agreement correct |
|---|---:|---:|---:|---:|
| sw090 |164|0.6834|2|2/287|
| sw091 |352|0.9027|3|9/99|
| sw119 |398|0.6834|3|10/53|
| sw133 |439|0.7334|3|2/12|

[Omissions](preind.csv) drop evaluated dates while keeping the original out-of-date decisions fixed. Catalogue membership already used full timing. These comparisons cannot establish prospective performance or caller identity.

Run `python3 -IB experiments/ipi-trace/preind.py S19A.csv` with [Assayag et al.'s retagged table](../../SOURCES.md#s19a-retagged-deployment) from the Dominica Sperm Whale Project. The [script](preind.py) shares [link eligibility](trace.py) and [@lemonleks's pair list](../../tools/coda-pairs.md), then independently uses the largest absolute deviation among the two intervals and their sum.
