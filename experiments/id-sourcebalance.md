# Capping each coda preserves the same lists, including false suggestions

[Plan](id-sourcebalance-plan.md) · [Sessions](id-sourcebalance-sessions.csv) · [Paired totals](id-sourcebalance-summary.csv)

Reproduce sourceverify beca70c56 with exactly the same earlier-day references, fixed 0.10 ms radius and optional day-end photo intersection. Keep both 12 original 128+ sessions and the broader 19 with at least 16 IPIs. No parameter was adjusted. Unlike #1057 this changes the contribution of individual codas under actual historical rosters.

The original 16 measurements come from two to six codas, up to nine values from one coda. Taking a median of within-coda medians on those same samples changes 15 of 19 query medians. Taking at most four IPIs from each successive nonoverlapping coda changes ten of 19. It uses four to six codas. The largest movements are 0.0160 and 0.0167 ms respectively. **Neither changes any list** on either gallery. No coda needed skipping for temporal overlap among complete batches. Nonoverlap is defined by annotated bounds and does not guarantee independent sources.

## A second disjoint batch

Use the next codas without reusing any from the first capped batch. All 12 original sessions qualify. On the broader panel sw078b and sw115b lack a second complete batch. Count both as support refusals, outside the table below. Here false entries include every wrong candidate in a nonempty list, including extra names beside a correct answer. Empty lists include empty galleries.

| Common sessions | Gallery | Batch | True retained | False entries | False singletons | Empty |
|---|---|---|---:|---:|---:|---:|
| 12 | Earlier | First | 4 | 6 | 3 | 5 |
| 12 | Earlier | Second | 3 | 7 | 3 | 6 |
| 12 | With photos | First | 4 | 0 | 0 | 8 |
| 12 | With photos | Second | 3 | 0 | 0 | 9 |
| 17 | Earlier | First | 6 | 20 | 3 | 5 |
| 17 | Earlier | Second | 5 | 19 | 4 | 6 |
| 17 | With photos | First | 6 | 2 | 1 | 10 |
| 17 | With photos | Second | 5 | 2 | 1 | 11 |

JOCASTA (sw133a) loses the sole correct suggestion after a +0.0167 ms shift from the original median, even with photos. FORK (sw090b) gains a false competitor without photos. TWEAK (sw078c), a first observation, goes from three wrong candidates to one without photos. On all 19 first batches the photo rule made two false singleton suggestions. The apparent fall to one on the second batch partly reflects loss of sw115b, where a false singleton had occurred. The same 17 sessions retain one such error in both batches.

Repeated measurements on the same deployments are dependent. Changes identify sensitivity to the sampled interval and cannot validate the source or justify a preferred batch. A singleton remains a review suggestion.

## Replay

As in sourceverify, Python 3.11 and openpyxl 3.1.5 with #1441 data and S1663B photos in D. The two derived session tables are hash checked. The CSV shift is in milliseconds relative to the original first 16. The summary compares supported batches to original decisions on the same deployments.

```
python -IB experiments/id_sourcebalance.py D ../research-id-sourceledger/experiments/id-sourceledger-sessions.csv ../research-id-sourceverify/experiments/id-sourceverify-sessions.csv
git diff --exit-code -- 'experiments/id-sourcebalance-*.csv'
```
