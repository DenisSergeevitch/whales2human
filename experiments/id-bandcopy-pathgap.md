# Similar start gaps leave only six discordant comparisons

[Plan](id-bandcopy-pathgap-plan.md) · [Code](id-bandcopy-pathgap.py) · [Aggregates](id-bandcopy-pathgap.csv)

Only **six of 28 conflicts** in [#3342](https://github.com/DenisSergeevitch/whales2human/pull/3342) enter the matched comparison. Four occur on the odd side and two on the even side. The prespecified sign and discordance conditions hold narrowly across all groups, including after omitting March 31. **Only one group contributes a positive net difference.** After restricting to groups compatible with two paths, only that group has any discordance. There is too little comparable support to separate a general order effect from time proximity.

## Where the conflicts go

Of 2,015 odd and 1,800 even opportunities, 25 and three respectively conflict. All 63 opportunities whose surviving spans overlap strictly on both clocks are odd, including eight conflicts. There is no even comparison in that stratum. Among the remaining 20 conflicts, only five odd and two even have a counterpart within 100 ms of the same start gap in the same group. One of those odd conflicts loses its counterpart to a closer match. The unmatched cases cannot tell us what would happen under the opposite parity.

| Panel | Groups matched / eligible | Comparisons | Odd only | Even only | Neither | Groups with discordance | Equal-group difference, percentage points |
|---|---:|---:|---:|---:|---:|---:|---:|
| All |18/44|758|4|2|752|2|+0.236|
| Omit March 31 |6/24|185|4|2|179|2|+0.709|
| Two paths feasible |17/43|684|2|0|682|1|+0.250|
| Feasible, omit March 31 |5/23|111|2|0|109|1|+0.851|
| Previously informative |6/8|454|2|0|452|1|+0.709|
| Informative, omit March 31 |2/4|71|2|0|69|1|+2.128|

No comparison has a conflict on both sides. March 31 supplies 573 comparisons with no conflicts. The April 1, 2015 group incompatible with two paths supplies two odd and two even conflicts. Two odd conflicts in one April 29, 2014 group give the entire net difference. March 19 has two comparisons without conflicts. Neither May 12, 2016 group contributes a comparison.

## What was held fixed

Within each joint group, pair two link pairs of opposite index separation parity with the same overlap status. Use first-mark midpoint separation in milliseconds and retain the smallest absolute mismatch first without reusing a link pair. Links may recur. In 205 of 758 comparisons the two sides share a link. Mean absolute gap mismatch is 44.78 ms. Odd gaps are 4.31 ms shorter on average. Unmatched groups receive no weight. CSV fields ending in available count opportunities with any candidate before greedy selection. The other stratum includes any pair lacking strict overlap on both clocks.

This controls only the gap between starts. The [#3335 condition](https://github.com/DenisSergeevitch/whales2human/pull/3335) tests every surviving mark pair, whose time distances can differ even at identical start gaps. The feasible and informative subsets condition on graph outcomes. These reused linked records do not supply independent trials, verified voices or a causal comparison.

Run `python -IB experiments/id-bandcopy-pathgap.py ../inputs` with the adjacent [pinned reconstruction](id-bandcopy-pathorder.py) and [input files](id-bandcopy-pathorder.md). The script checks its dependency, 3,815 opportunities, 28 conflicts, all group counts and overlap-stratum sums. No input tables redistributed. Exploratory analysis by Codex for @alitsvin using Assayag et al. [S19A](../SOURCES.md#s19a-retagged-deployment), Dominica Sperm Whale Project observations and @lemonleks' [#3074 catalogue](https://github.com/DenisSergeevitch/whales2human/pull/3074). Independent receiver evidence remains necessary.
