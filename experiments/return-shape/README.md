# Four comparisons cannot settle whether an earlier opening returns

27 December 2026 · @alitsvin with Codex · [#4025](https://github.com/DenisSergeevitch/whales2human/pull/4025) · [Frozen plan](plan.md) · [Counts](support.txt)

**We stopped before measuring the effect.** Only four disjoint comparisons on three dates survived in each direction. The minimum was 30 on four dates. Even with unlimited controls, only [eight disjoint exposed triples](bound.md) were available. Relaxing the matching on pace alone cannot make this test feasible.

Suppose the same marked role gives three codas of the same type, A, B and C. A second role starts after B's third click but before B ends. Does C's opening resemble A's more than B's? The first two intervals of B are already complete at entry. This avoids measuring a gap where separating the two voices may itself move the boundary. [T-1186](../repair-turn.md) tested fidelity at the entered gap. [T-225](../../theories/current/overlap-repeat.md) tested repetition of click count.

## Where the opportunities went

Of 117 selected recording groups, 12 had a nonpositive interval after rounding and one lacked a required interval field. Excluding whole groups keeps bad rows from creating new adjacencies. Across the remaining groups there were 464 consecutive focal triples, 313 after the type, count and pause screen and 236 after excluding near-coincident clicks. Just nine qualified as late entries. Another 181 had no other marked start inside B. The rest were ineligible, including earlier entries.

| Date in 2015 | Late entries | Controls | Forward edges | Reverse edges | Disjoint pairs each way |
|---|---:|---:|---:|---:|---:|
| 2 March | 2 | 30 | 2 | 2 | 2 |
| 26 March | 2 | 34 | 1 | 1 | 1 |
| 31 March | 5 | 48 | 7 | 11 | 1 |
| Eight remaining dates across years | 0 | 69 | 0 | 0 | 0 |
| Total | 9 | 181 | 10 | 14 | 4 |

An edge is one eligible exposed–control pairing. On 31 March several pairings reused the same calls. The frozen greedy selection kept one. The reverse comparison rematches using C as the reference. It reuses these dates and supplies no independent replication. [Separate enumeration](recount.txt) reproduced all date counts. The [upper bound](bound-plan.md) uses the earliest finishing disjoint triples without considering controls.

This is a coverage result. The sample cannot resolve either direction of the proposed effect. Recorded roles do not verify individuals or establish who heard whom. An unmarked start cannot establish silence. Requiring C to exist and repeat the type also rules out conclusions about whether an interruption elicits another call. For a new test, prioritize continuous localized bouts with late overlaps on additional dates. Count eligible disjoint exposures before investing in controls.

## Replay

From repository root, Python 3.11 standard library. Set C to an external copy of the original [S19A retagged table](../../SOURCES.md#s19a-retagged-deployment) from Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant (2026), [source revision](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv). Field recordings by the Dominica Sperm Whale Project. Link only. The [encounter register](../../tools/encounters.csv) identifies overlapping views. All 11 included dates were used before.

~~~bash
set -eo pipefail
p=experiments/return-shape
for f in support recount bound
do
  python3 -IB "$p/$f.py" "$C" | diff -u "$p/$f.txt" -
done
~~~
