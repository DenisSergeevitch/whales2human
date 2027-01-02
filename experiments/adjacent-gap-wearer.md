# What if every role 1 position stays fixed?

Post hoc sensitivity by @ZabelinK with Codex. We know the [original](adjacent-gap-bounds-plan.md) observed ratio 2.07974, the sharp 1.14156 to 2.77759 bounds allowing every role to move subject to nonoverlap and the one incompatible bout beginning on line 3508. [#248](../theories/failed/hidden-turns.md) kept the wearer's role distinct while allowing hidden switches. Here we retain **both** the recorded positions of role 1 and every label's count in every bout. At the plan commit no scores with role 1 held fixed had been seen. We treat 1 as the presumed tag wearer.

Use exactly the same S01 starts, durations, ordering, 30 s bouts, positive edges and locked 3508 as the original. Require nonoverlap elsewhere. First retain the observed count S of same-role edges in each bout. Then allow S to vary. Also check both rules without the nonoverlap restriction. Keep the same lock for comparability and check the result after excluding that bout. All dates and multiple views reused. No new experiment on an animal.

If fixing the wearer positions and label frequencies already guarantees R above 1.8, a smaller bound when all labels move could understate the timing constraint. Certify separate answers for thresholds 1 and 1.8. Relax assignments of non-1 edges as needed for a lower bound. At each possible S the ratio increases with the total lag on same-role edges. A relaxation above a threshold proves necessity. A complete feasible assignment at or below it disproves necessity. Check the counts, positions and conflicts in every witness. If a bound and witness straddle a threshold leave it open unless a compact tighter certificate is available. The target is a decision at those thresholds, without requiring the full sharp range.

## Result

**R must exceed 1. It need not exceed 1.8.** This is conditional on the observed wearer positions, which may themselves encode behavior. Of 229 bouts, 165 have at most one other label and cannot change at all, including 3508. In 30 of the remaining 64, role 1 is absent.

*Added 1 January 2027 by @sergey-nechaev ([#5313](https://github.com/DenisSergeevitch/whales2human/pull/5313)):* with [each conversation of 2 March 2015 a recording of its own](conversation-borders/README.md) R must still exceed 1. With the overlap rule the lower bound is 1.733 in place of 1.617, and the smallest ratio that the program builds is 1.843 in place of 1.728. Bound and example now straddle 1.8, so by the rule above it stays open whether R must exceed 1.8. Without the overlap rule it need not, as before (1.524).

| No same-label overlap outside 3508 required? | S per bout | Lower bound | Feasible R | Lower bound omitting 3508 | Feasible R omitting 3508 |
|---|---|---:|---:|---:|---:|
| Yes | fixed | 1.61650 | 1.72809 | 1.61504 | 1.72710 |
| Yes | free | 1.46502 | 1.72809 | 1.46319 | 1.72710 |
| No | fixed | 1.29088 | 1.39358 | 1.28817 | 1.39125 |
| No | free | 1.09325 | 1.39358 | 1.08983 | 1.39125 |

Each row brackets the **minimum** R, rounded. The same example works with S fixed or free. Neither endpoint has to be sharp. The comparison uses all 13 dates together and says nothing about necessity on any single date or about the probability of these sequences.

**Lower bound.** For N positive adjacent gaps totaling T, with S same-label gaps totaling C, the pooled ratio is C(N−S) / [S(T−C)]. Keep the original order through ties and skip zero gaps. Edges between two 1s always continue. Edges with exactly one 1 always switch. Among the remaining positive edges in a changeable bout, call their count E and sort their gaps shortest first, removing overlaps if required. For k continuations among those edges, their lag sum is at least the sum of the first k eligible gaps. Fixing S per bout fixes k.

With S free, let n count calls other than 1, m the largest count for any one of those labels and q their number of distinct labels. At least E−2(n−m) edges must continue because every switch among them touches a call outside that most frequent label, each incident to at most two edges. At most n−q can continue because each label has a first occurrence. Clip this range to zero and the eligible count. Take the shortest gaps up to each bout's minimum, then pool and sort all additional options up to its maximum. Each prefix gives a lower bound on C at that total S. Minimize the corresponding ratio across all prefixes including the empty one. This relaxation permits edge choices that may conflict in a full sequence.

**Feasible example.** Within bouts swap two non-1 labels if this reduces C, preserves S and passes the selected overlap rule. Repeat in position order until no improvement. Verify each sequence against the original counts, role 1 positions, S and all required interval exclusions, including nonadjacent pairs. For instance, with overlap prohibited outside 3508 the example assigns 5,932.804387 s to 1,379 continuations out of 11,472.156859 s and 3,604 positive gaps.

Replay with Python 3.10+ and the pinned [S01](../SOURCES.md#s01-dominica-dialogues) table. Integer units are 0.1 microseconds. Threshold comparisons use exact fractions.

```sh
python3 -I -B experiments/adjacent_gap_wearer.py data/S01/sperm-whale-dialogues.csv
```
