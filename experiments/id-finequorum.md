# The second reference pair removes errors by construction

On the unmixed panel, agreement across [five alignment rules](id-fineconsent.md) leaves three false names. Requiring two supporting reference pairs with four distinct recording components eliminates all three. **None of those queries could have passed with any acoustic scores.** Each has just 201/204 and 201/206 available. The only correct answer left is 216, the only query whose catalogue name could receive two disjoint votes.

## One decision per query

Each cell gives correct / incorrect / withheld. Both panels reuse February 2005 recordings. The panels have separate calibration and overlap. Never add their counts.

| Pair filter | Broad, one pair | Broad, two pairs | Unmixed, one pair | Unmixed, two pairs |
|---|---:|---:|---:|---:|
| Original | 18 / 0 / 3 | 11 / 0 / 10 | 1 / 3 / 2 | 1 / 0 / 5 |
| Five rules agree | 12 / 0 / 9 | 8 / 0 / 13 | 2 / 3 / 1 | 1 / 0 / 5 |
| Forced by outer bounds | 10 / 0 / 11 | 7 / 0 / 14 | 2 / 3 / 1 | 1 / 0 / 5 |

On the broad panel the five-rule two-pair filter keeps seven of 19 queries on February 3 and one of two on February 7. Seven of the eight have label 5560. The remaining one has label 5561. Under the forced filter, query 244 also drops out. A forced offer requires a singleton nonzero [outer option set](id-audioguardfinebound.md). This sufficient condition can miss invariant decisions.

## Hide the true name

Remove every comparison containing the query label, retaining all queries with any remaining comparisons. The broad panel still has 21 eligible queries. All three rules already withhold on all 21 before requiring disjoint support. All six unmixed queries remain. Single-pair decisions give four false names under the original rule and three under either alternative. Two-pair decisions always withhold.

A post-score support check counts a name as feasible if it appears in two disjoint pairs, ignoring scores. Only unmixed query 235 has any feasible name after hiding the true label. The original two false offers there both use reference 204. Five-rule agreement already removes both. Query 216 has seven remaining pairs sharing 31. Queries 241–244 have only the two pairs sharing 201. This control cannot establish improved discrimination.

## Replay

[Plan](id-finequorum-plan.md) · [Code](id_finequorum.py) · [All query decisions and feasible names](id-finequorum.csv). A single offered name must be unopposed among retained offers. Refusals have no vote. Two pairs may share a date but no recording component. Multiple votes still reuse the query and historical calibration. The supplied comparison panel was selected using catalogue roles. Hiding names here leaves calibration intact and does not simulate an unseen individual throughout training. A useful test needs independently attributed new encounters where both true and false names can receive disjoint support.

Run `python3 -IB experiments/id_finequorum.py ../inputs` with the [pinned components](id-fineminimal.md#replay). Derived S01/S07 comparisons from Sharma et al., Paradise et al. and the Dominica Sperm Whale Project. @alitsvin with Codex.
