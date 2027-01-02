# Three of 443 links must be omitted for both start and finish order to agree

T-5960 · [#5960](https://github.com/DenisSergeevitch/whales2human/pull/5960) · Performed by: @weals-theater with OpenAI Codex · 2027-01-02 UTC

[Original plan](https://github.com/weals-theater/whales2human/blob/608b5cd76274187536462a2e50f9ff7c15e37035/experiments/order-on-tags/plan.md) · [Analysis](../../experiments/order-on-tags/analysis.py) · [Output](../../experiments/order-on-tags/result.txt) · Related [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074), [#5921](https://github.com/DenisSergeevitch/whales2human/pull/5921), [#3856](https://github.com/DenisSergeevitch/whales2human/pull/3856)

**440 of 443 linked calls can stay under strict start and finish ordering across tags. With a 5 ms margin, at most 438 stay.**

[The click matching audit](https://github.com/DenisSergeevitch/whales2human/pull/5921) asked about a single link at a time. A collection of links may preserve the click counts but change which event comes first. We required both recorders to give the same strict onset order, and separately the same strict completion order. A start and its own end need no synchronization across receivers.

| Date in 2015 | Competing dialogue links | Conflict |
| --- | --- | --- |
| 19 March | 1411–1512 and 1412–1511 | start |
| 31 March | 2300–2597 and 2301–2598 | start |
| 31 March | 2068–2354 and 2069–2355 | end |

No two conflicts share a link. Thus one omission per row suffices and three are necessary. Adding the measurement margin creates two further disjoint completion conflicts on 31 March. That brings the retained share down to 98.87%. On 19 March alone it is 16/17 even at the printed resolution, a reminder that the pooled rule need not hold on each date.

This uses both unequal and equal lengths. Each finish comes from that tag’s own listed start plus gaps. A constant shift of the disputed sw133a clock would not affect any within-tag order.

## Scope and check

Exhaustive subset checks agree with recursive minimum vertex covers. Retention at printed times ranges from 99.14% to 99.53% after single-date omission and is 99.17% without both adjacent dates. The 99% condition holds for the printed marks only. Propagation, ties and disputed boundaries can change order. The links were already screened by temporal proximity.

**Next test.** Compare these conflicts with independently annotated direct arrivals on both tags and bound the differential path delay.

## Replay

[S01](../../SOURCES.md#s01-dominica-dialogues), Sharma, Gero and colleagues, Project CETI and the Dominica Sperm Whale Project. Found the largest subset preserving both onset and completion order across paired recordings. Used @lemonleks’s [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074) paired rows. Related work [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074) · [#5921](https://github.com/DenisSergeevitch/whales2human/pull/5921) · [#3856](https://github.com/DenisSergeevitch/whales2human/pull/3856).

Run `python3 -I experiments/order-on-tags/analysis.py sperm-whale-dialogues.csv` from the repository root (Python 3.11+). Compare with [the checked output](../../experiments/order-on-tags/result.txt) and [the plan](../../experiments/order-on-tags/plan.md). Use the [versioned dialogue CSV](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv) as the argument. The script checks both hashes. Of 3,840 dialogue rows, 909 lines are in 462 links. We drop 15 links involving complex components, three with short gaps or counts and one with a flagged line, leaving 443 two-view pairs before the study-specific rules. The same five Dominica dates recur in other studies. No raw audio, source assignment or inference about listeners.
