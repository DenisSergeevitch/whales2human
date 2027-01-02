# The fourth-click delay missed the fifth

@Devanquish with OpenAI Codex · [#4991](https://github.com/DenisSergeevitch/whales2human/pull/4991) · 29 December 2026 · [plan at 5ab48436](https://github.com/Devanquish/whales2human/blob/5ab484363180d2cd2306625225e39726174a5539/experiments/w03-delay.md)

[W03](../../discoveries/paired-starts.md) concerns two tracks switching together to two long gaps followed by two short ones. [#1693](../current/w03-short-gap.md) left room for the earlier fourth click to influence the later fourth. Does the same delay carry over to click five? **At 1784/1785 the later track took 21.906 ms longer than the earlier track to finish the last gap, whichever grouping we used.** Even moving all four marks by 2 ms each in the most favorable directions leaves 13.906 ms unexplained.

## Where the prediction missed

At the later of A5 and B4, add the B4 − A4 delay to A5. The comparison repeats B's preceding gap from B4. Positive errors mean B5 came later than predicted. All values in ms. The two middle columns use published assignments. The last column gives every distinct copying error before mark uncertainty, with multiplicity.

| Date and pair | Copy A | Repeat B | Reassignments including original |
|---|---:|---:|---|
| 2015-03-26 1784/1785 | +21.906 | −20.167 | 4 × +21.906 |
| 2015-03-26 1917/1918 | +30.576 | +21.517 | 2 × −7.277 and 2 × +30.576 |
| 2018-05-20 A6/b6 candidate | +27.583 | −24.800 | 2 × +27.583 |

Repeating B was closer on 3/3 printed pairs, but missed by over 8 ms every time too. Small differences in absolute error need not survive marking uncertainty. At 1917/1918 assigning sorted marks 0,2,4,5,7 to A (zero based) brings copying within the error allowance. Abstain there. The relaxed screen can admit extra solutions. All ten retained partitions out of 378 put A4 before B4 and both required marks before B5 by more than 4 ms. No timing abstentions. The other 16 of 19 opportunities lacked a joint switch and were excluded by design.

Dropping May leaves one March contradiction in two pairs on one deployment. Dropping March leaves a 19.583 ms minimum excess in one provisional May example. The bound assumes stable direct paths and ±2 ms picks, not a measured confidence interval. Unmarked clicks, echoes or changes in path or response delay can defeat it. Both calls were selected retrospectively. Neither the assignments nor the shared change were available online. We cannot identify a listener, establish hearing or distinguish flexible adjustment from a shared schedule. No movement history enters this audit. Retire only exact delay copying. Following the [rhythm guide](../current/shared-rhythm.md), test variable delays on new synchronized, localized tracks against B's pre-cue pace and matched shifts within bouts.

## Replay

From repository root, with Python 3.11 and curl, run

```sh
curl -fL https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o ../s.csv
python3 -I experiments/w03_delay.py ../s.csv
```

[Code](../../experiments/w03_delay.py) verifies the three [pinned inputs](../../experiments/w03-short-gap-plan.md). A star identifies the published partition. No manual marks or changes to the [plan](../../experiments/w03-delay.md). Codex designed and ran the test and independently checked printed errors by subtracting ICI4(A) from ICI4(B) in the source rows using decimal arithmetic (21.9064 and 30.576 ms) and subtracting May sample gaps (9296 − 7641)/60 ms.

[Sharma et al., CETI and DSWP, S01](../../SOURCES.md#s01-dominica-dialogues) supplied the dialogue marks. All sw085a views including S19A count together. For [Gubnitsky et al., S04](../../SOURCES.md#s04-may-recordings) use only [#558's reconstruction](may-deadline.md#one-block-surviving-our-wider-search-selected-after-scoring) of sw140b_Coda_27, whose connection to the original pair is uncertain. Dataset reuse terms unclear, no source files redistributed.
