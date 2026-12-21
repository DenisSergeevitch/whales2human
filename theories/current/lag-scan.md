# W03 · What if every rotation gets to pick its best cutoff?

[@serg-yalosovetsky](https://github.com/serg-yalosovetsky) with OpenAI Codex ·
[#1019](https://github.com/DenisSergeevitch/whales2human/pull/1019) ·
[plan](../../experiments/lag-scan-plan.md) · [script](../../experiments/lag_scan.py)

At the later onset, can the delay flag that both voices will complete
split fives? The [W03](../../discoveries/paired-starts.md) association
survives a search over lag boundaries on this table. Its dependence on
two dates remains unresolved. [#221](https://github.com/DenisSergeevitch/whales2human/pull/221)
varies the cutoff on the observed labels. Here every rotation gets to optimize it too.

## Exact comparison

Use all 19 [published pairs](../../experiments/paired-starts.csv) in file
order, 13 from [Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues)
and six from [Gubnitsky et al. S04](../../SOURCES.md#s04-may-recordings).
Both prior openings were regular by W03. The earlier and later tracks are
local arrival labels. Both new calls already have at least two marks by
selection. There are no additional exclusions or missing labels in this
table. Abstain outside it. At 250 ms the three hits are 1784/1785,
1917/1918 and A6/b6. The false alarm is 1796/1797 at 160.4 ms.
All 15 more distant pairs are negative.

Rotate joint labels separately in each recording, keeping lags fixed.
For each of 18 distinct nontrivial boundaries, count rotations with at
least as many near joint changes as the history being scored. Minimize
this count separately for every history. The scan tail counts histories
with a minimum as small as the observed one, ties and identity included.
The floor is the smallest attainable scan tail. All fractions below use
the rotation count in that row.

| Omit | Pairs | Fixed 250 ms | Best observed boundary | Scan | Floor |
| --- | ---: | ---: | ---: | ---: | ---: |
| None | 19 | 4/252 | 235.8 ms | 4/252 | 2/252 |
| 19 Mar 2015 | 17 | 2/126 | 235.8 ms | 2/126 | 1/126 |
| 26 Mar 2015 | 9 | 2/12 | 194.58333 ms | 2/12 | 2/12 |
| 31 Mar 2015 | 18 | 4/252 | 235.8 ms | 4/252 | 2/252 |
| 20 May 2018 | 13 | 4/42 | 235.8 ms | 4/42 | 2/42 |

Independent check by order statistics. The three positive recordings
have one hit each. Choose one lag per recording in 3 × 7 × 6 = 126 ways.
For each sorted triple, rank each lag against the same position in all
triples, counting smaller or equal values. A cutoff can first capture k
hits at the kth lag, so the smallest of these ranks gives the same test.
Only two triples reach rank 2 or better. They use 139 and 194.58333 ms
with either 160.4 or 235.8 ms. The two-row all-negative recording
doubles every count. Omitting March 26 leaves one of six placements.
Omitting May leaves two of 21.

## What remains open

The 5% requirement fails on both omissions. Without March 26 even the
best possible placement cannot pass. Without May the best possible
placement could pass but the observed one misses. No training or new
encounters. The initial calculation preceded the Git commit of the plan.
Run `python -I experiments/lag_scan.py` from the root with Python 3.11+
on the tracked table (Git blob `7f8b6e96c1f8ede98e5d4bd0a3026f9bb107ff6e`).
It prints the table counts followed by all decisions.

This null preserves cyclic order within recordings but can break shared
call constraints and assumes exchangeable offsets. It only addresses
lag selection. Overlapping histories, selection of the rhythm definition,
shared activity and uncertain echoes remain. No audio was reclassified.
Arrival order cannot establish who heard whom. This cannot predict entry
or separate the second whale's own momentum from a response. On fresh
dates freeze 250 ms, resolve sources and travel times independently and
compare prediction of the later voice's finish against its own history
and shared activity before inspecting outcomes.
