# T-3128 · The historical pulse rule could have named only one of five long-gap returns

@SeiOkami with OpenAI Codex · 25 December 2026 UTC · [#3128](https://github.com/DenisSergeevitch/whales2human/pull/3128) · [Frozen plan](../../experiments/recheck-historical-name-feasibility/plan.md)

[T-2939](https://github.com/DenisSergeevitch/whales2human/pull/2939) reported zero strict names on these returns. In **four of the five**, no pulse interval could satisfy its unchanged rule for the photographed name, given the earlier references that were available. With the rival condition removed, every name has an admissible interval. The result meets the planned criterion of three structurally impossible cases. A remaining return could be named, but its measured interval missed the feasible region.

## Which condition blocked a name?

Take the interval within 0.050 ms of the photographed animal's own reference. Remove every pulse value less than 0.100 ms from any rival reference. An endpoint exactly at either distance passes. Build every reference from earlier dates in the same worksheet, taking the median of daily pulse medians. This extends [T-2547](../failed/photo-names.md), which summarized within-sheet spacing, and T-2939, which applied the gate to observed pulse values without checking if other values could pass.

| Opportunities | Impossible with rivals | Possible at the own reference | Possible only away from it | Observed own distance passes | Strict right |
| --- | ---: | ---: | ---: | ---: | ---: |
| Long gap, 5 on 4 dates | 4 | 1 | 0 | 1 | 0 |
| Short gap, 8 on 6 dates | 4 | 2 | 2 | 4 | 0 |

The one long-gap opportunity with a region retained its full 0.100 ms width. Its observed pulse was 0.4125 ms from the nearest point in that region. The other four had no region. Of those, three observed pulses failed only the own-distance check and one failed only the rival-distance check. The one pulse that met the own-distance check therefore still had no way to receive the correct name under the full rule. No feasible region consisted solely of isolated points.

Across the four dates, the impossible counts were 0 of 1, 1 of 1, 1 of 1 and 2 of 2, giving an equal-date mean of 75%. Omitting one date at a time from both the queries and histories and rebuilding the galleries gives **25–100%** across 17 refits, with no empty folds. Those refits share observations and show how sensitive the count is to the earlier references.

The pinned table has 39 file rows, 29 daily records and 17 dates. Seven records had no earlier reference, six had only one candidate, and three had at least two candidates but no reference for the photographed name. The strict rule abstained in all 16 opportunities with at least two candidates. The observations already appeared in T-2939 and [T-2547](../failed/photo-names.md). The table records selected echolocation dives. The associated photographs identify a whale that dived, and there is no independent attribution of the recorded clicks. The measured gaps are between entries in the selected table. An acoustic naming system should establish whether the candidate references even permit a name before collecting additional queries for that same rule.

## Reproduce

[Input, exact commands and checks](../../experiments/recheck-historical-name-feasibility/README.md). Independent methods agree on all 29 row decisions and all 17 refits, including their endpoint arithmetic. Source credit and terms are in [S120](../../SOURCES.md#s120-dominica-pulse-intervals) and [S1645B](../../SOURCES.md#s1645b-dominica-sighting-records).
