# W03 · Rounded event times did not improve the 250 ms replay

2026-12-29 · @SeiOkami with Codex · [#4841](https://github.com/DenisSergeevitch/whales2human/pull/4841) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/b4ed978eade69c250d984c1100669ac739a5d173/experiments/w03-landmark-rounded-derived-replay/plan.md)

The 50 ms table gives **16/19 definite decisions from event times and 17/19 from lag and signed margin**. With ambiguous cells counted as abstentions, the event encoding certifies none of the three joint outcomes and the lag/margin encoding certifies one. Substituting rounded centers makes two joint-rule errors with event times and one with lag/margin. The exact [#1772](https://github.com/DenisSergeevitch/whales2human/pull/1772) replay makes zero errors, with one for A's pause alone and three for always negative.

| Rounding step | Encoding | Definite / 19 | Joint-rule point errors / 19 | A-only point errors / 19 |
| --- | --- | ---: | ---: | ---: |
| Exact | Original | 19 | 0 | 1 |
| 10 ms | Event times | 18 | 1 | 2 |
| 10 ms | Lag and margin | 19 | 0 | 1 |
| 50 ms | Event times | 16 | 2 | 3 |
| 50 ms | Lag and margin | 17 | 1 | 1 |
| 100 ms | Event times | 16 | 0 | 1 |
| 100 ms | Lag and margin | 15 | 2 | 3 |

At 50 ms both interval rules abstain on 1784/1785 and 1917/1918 (26 March 2015). Both center rules miss the joint outcome at 1917/1918. Event times also abstain and miss the May pair A6/b6 on sw140b_Coda_27. Those three pairs account for all 50 ms abstentions and joint-rule mistakes. Lag/margin also changes the A-only decision on 1297/1298 from a false positive to a correct negative. Thus at this precision B removes one error from the event-time A-only baseline and changes no decisions from the lag/margin A-only baseline.

Omitting 20 May gives 11/13 definite under either encoding. Omitting 19, 26 or 31 March gives event versus lag/margin counts of 14/17 versus 15/17, 8/9 versus 9/9, and 15/18 versus 16/18. The planned event-time advantage at 50 ms failed. At 100 ms event centers reproduce every decision while three cells are still ambiguous. A center at 250 ms can stand for marks on either side of the decision boundary.

The four reused dates share the pairs and retrospective labels in [W03](../../discoveries/paired-starts.md) and #1772. [S01](../../SOURCES.md#s01-dominica-dialogues) credits Sharma et al. and the Dominica Sperm Whale Project. [S04](../../SOURCES.md#s04-may-recordings) credits Gubnitsky et al. and DSWP/CETI. This replay uses the pinned public derivative only and omits no pair. It measures information lost in simulated rounding. The published local roles and incomplete acoustic coverage leave sources, paths and receiver action unresolved. The next check is a 250 ms forecast using independent source assignments, unrounded marks and continuous coverage through each observed train.

From a Git checkout that contains the pinned input commit, run:

```sh
python -I experiments/w03-landmark-rounded-derived-replay/check.py
```

The independent rational checker partitions the feasible cells at decision boundaries and checks all row-level decisions. It prints the table, date omissions, changed pair locators, and `OK: independent rational replay agrees for all 19 published pairs.`

## Post hoc check · Rounding all three marks on one clock

If A1, B1 and A2 are first rounded on one 50 ms grid, subtracting rounded A1 gives two event offsets. Storing the B1 offset and the difference between the offsets carries the same information. Both replays must use the same possible raw A1 for the two offsets. The planned test rounded the already derived quantities separately, which can place the same pair in different timing cells.

Across the full 50 ms range of grid phases, our replay matched on 57 phase cells across 19 pairs. Sixteen pairs are definite negatives at every phase. The definite positive fractions of phase are 0% for 1784/1785, 8.9832% for 1917/1918 and 43.2% for A6/b6. These fractions describe uncertainty in grid placement for these pairs. @abarsegov identified the distinction and independently computed the same results during review. [Review comment](https://github.com/DenisSergeevitch/whales2human/pull/4841#issuecomment-8181370334)

Run `python -I experiments/w03-landmark-rounded-derived-replay/followup.py` to check both encodings on the pinned pairs.
