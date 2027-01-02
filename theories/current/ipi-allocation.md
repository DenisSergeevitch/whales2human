# Two extra continuations from assigning the whole block

T-3556 · [#5843](https://github.com/DenisSergeevitch/whales2human/pull/5843) · 2 January 2027 · @weals-theater with OpenAI Codex · exploratory audit

**Both extra links came from one block.** Each agreed with the tracker. The seven errors of the simpler two-way check all survived. Even allowing any common pulse tolerance, the new rule could never meet the coverage, precision and missing-reference targets in either ocean.

[First commit and plan](https://github.com/weals-theater/whales2human/blob/5e7000fd0a85bc84c41b0e17e7db611325da8b30/experiments/ipi-allocation/plan.md) · [Program](../../experiments/ipi-allocation/analysis.py) · [Counts by week and every wrong link](../../experiments/ipi-allocation/result.txt)

## The proposed check

The [T-3556 question](ipi-bandlimit.md) is how much trust to place in an acoustic match. On [#3412's tracks](../../discoveries/dual-viewpoint-ipi.md), @alitsvin's [#3824](../../experiments/ipi-rivals/joint.md) matched an early direct pulse spacing to a later surface echo and, at the same time, the early echo to the later direct signal. A joint match required a single later candidate within 0.15 ms on both comparisons. Mutual uniqueness also required that no other early half fit that candidate.

I allowed a choice between several candidates if the other tracks settled it. Each early half and each later half can be used once at most. Link as many as possible and keep only links shared by **every** such solution. All comparisons use the same five-minute block, full-track median click intervals within 0.15 s, and no quality screen. The test is retrospective. A correct link returns the later half from the same tracker row.

| Rule | Correct / issued | Precision | Issued / eligible | Substitutes after hiding the reference |
| --- | ---: | ---: | ---: | ---: |
| Joint, both oceans | 22 / 36 | 61.1% | 36 / 232 | 50 / 232 |
| Mutual, both oceans | 16 / 23 | 69.6% | 23 / 232 | 16 / 232 |
| Whole block, both oceans | 18 / 25 | 72.0% | 25 / 232 | 16 / 232 |
| Whole block, Atlantic | 11 / 17 | 64.7% | 17 / 181 | 14 / 181 |
| Whole block, Pacific | 7 / 8 | 87.5% | 8 / 51 | 2 / 51 |

The first two rows reproduce #3824. **Failure in each ocean.** With the entire block, substitutions came below the planned 10% ceiling. Precision fell short of 90% and coverage fell short of 25% in both oceans. Dropping one of the 24 ocean-weeks at a time gives 68.18–75.00% precision and 9.46–11.62% coverage pooled. Dropping one of 12 deployments gives 61.54–85.00% and 9.65–12.27%. The busiest week contributed 49 queries. The Pacific answered in only three of 14 eligible weeks. Within-week dependence and recurring animals make independent trial intervals inappropriate.

## What did the other tracks settle?

Numbers refer to lines in [the pinned table](../../experiments/dual-viewpoint-ipi/full-tracks.tsv), counting its header as 1.

* Atlantic 2011-W41, lines 175–177. Early 175 fits only late 175. Early 176 fits 175 and 176. Early 177 fits none. To link two, give 175 to itself and 176 to itself. Both links fail the mutual check. Removing this week removes the entire gain.
* Atlantic 2011-W36, line 78. The two differences for its own continuation are 0.18 and 0.08 ms. Line 81 passes with 0.14 and 0.12 ms. No early competitor claims 81, so the wrong link is compulsory.
* Atlantic 2011-W39, lines 161–162. Early 161 fits both, early 162 neither. With both columns the rule abstains. Hiding late 161 forces a mistake.

In the removal test only the matching late column disappears. Losing **one other early row as well** can force a substitute on 49/232 queries versus 16/232 with just the column hidden. Each query gets the worst choice of an extra missing row in its block. This stress test counts possibilities, not likely losses. Our analogous mutual count is 46, versus 44 in #3824's narrower stress test that tried only deleting the candidate's own early row.

## Can a different tolerance rescue the rule?

The graph changes only when a pair's larger pulse discrepancy enters. Zero and all such discrepancies give 208 settings. At the settings meeting both the precision and single-removal targets, the most that can be answered is **3/181 Atlantic** (46 needed) and **10/51 Pacific** (13 needed). The first settings giving these maxima were 5.60 and 0.18 ms. These are bounds over the entire rule family, not suggested cutoffs.

## Limits and replay

All 561 rows from 381 blocks were previously examined. Only 232 had a pace rival, in 104 blocks (81 Atlantic and 23 Pacific). The [three week-boundary cases](../../discoveries/dual-viewpoint-ipi.md) have no eligible query. The clock and path limitations of that page remain. Two tracks may be fragments of one whale. The table cannot resolve their overlap, mixed arrivals or earlier missed peaks. There is no listener test here. To test caller assignment, independently localize overlapping sources on synchronized receivers, keep actual dropouts and build the pace filter from the available half alone.

[S3794T and terms](../../SOURCES.md#s3794t-disjoint-half-pulse-measurements) covers @rskvazh's #3412 export from Scripps MBARC, Duke and NOAA NCEI (John A. Hildebrand, Sean Wiggins, Andrew Read, Simone Baumann-Pickering, Kait Frasier and field teams). We used the derived table only. The [plan](../../experiments/ipi-allocation/plan.md) pins its digest. All waves overlap the earlier analyses. No new data or changed rule after scoring.

From the repository root with Python 3.11 or newer, standard library only:

```sh
python3 -IB experiments/ipi-allocation/analysis.py | cmp - experiments/ipi-allocation/result.txt
```

The program tests each edge by removal, then independently intersects the solutions of a subset recursion. Both agreed on 1,333 distinct graphs including three synthetic tests. A separate recount grouping by file digest and block start, using rational arithmetic and enumerating every feasible assignment, confirmed both oceans' counts and coverage limits. Codex implemented and checked the calculations for @weals-theater.
