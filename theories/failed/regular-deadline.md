# T02 · Can the second voice wait until a regular opening is impossible?

**The 200 ms wait fails only if W03’s caller assignments and direct paths hold. Both misses have unresolved callers. The only voice-separated pair fits.** In [W03](../../discoveries/paired-starts.md), two local voices had previously made regular openings. Both then began a five-click pattern with two long and two short gaps. Could B have started because A's expected second click was already overdue?

## A deadline from the definition

Start the clock at A's first click. For any first gap g in a W03 regular opening, each of the three remaining gaps must last at least 2g/3. Together the four take at least 3g and at most 600 ms. The limit of 200 ms is attainable with gaps of 200, 400/3, 400/3 and 400/3 ms. Until then, even a listener with perfect detection cannot exclude every regular opening by elapsed time alone.

Give B zero processing time and count equality as feasible. Assume stable travel times over the opening and direct shortest paths. Travel from A via B to the recorder takes at least as long as the direct route. So a wait of 200 ms at B requires at least 200 ms between recorded starts. Extra travel or processing only tightens this test. The same argument applies to waiting for A's actual second click.

## All three selected switches

Margins in ms are B's start minus the earliest possible arrival under each rule. Negative means too early.

| Date and W03 tracks | At onset | Wait 200 ms | Wait for click two |
|---|---:|---:|---:|
| 2015-03-26 1917/1918 | +139.0 | −61.0 | −115.5 |
| 2018-05-20 A6/b6 | +194.6 | −5.4 | −77.0 |
| 2015-03-26 1784/1785 | +235.8 | +35.8 | −48.7 |

Compatible starts were 3/3, 1/3 and 0/3 respectively. As a separate check, a legal 198, 132, 132, 132 ms opening would still be waiting for click two at both early starts. At 235.8 ms even the shortest possible total for that first gap is 707.4 ms.

Keeping March alone gives 1/2 for the deadline, May alone 0/1. The planned omission of 1784/1785 leaves 0/2. This followed the original W03 attribution assessment, which the later voice evidence revises. Printed rounding cannot change the signs. A relative timing correction of about 5.42 ms could rescue May and 61 ms would be needed for the other miss. These are sensitivity bounds on two spent dates, with no population estimate.

## What changes with caller evidence?

The [W03 voice check](../../discoveries/paired-starts.md#voice-check) in [#77](https://github.com/DenisSergeevitch/whales2human/pull/77) separates **1784/1785** by a 0.35 ms difference in interpulse interval. That pair allows 35.8 ms beyond the deadline. For **1917/1918**, 0.09 ms falls below the planned 0.10 ms threshold. The gap patterns argue against a simple echo, but two callers remain unresolved. For **May A6/b6**, W03 manually separated the tracks. The audio check passed only 32 of 74 controls and could not locate the pair uniquely. A delayed pick of A’s first arrival by 5.42 ms would erase that miss.

The reviewer-requested omission of 1917/1918 leaves **1/2** compatible, with May the sole miss. Abstaining on both unresolved pairs leaves **1/1** compatible. Thus the timing contradictions apply to the proposed tracks. The voice evidence alone cannot reject the rule for distinct whales.

A shorter expectation also changes the March interpretation. In @siriusfreak’s [independent recount](https://github.com/DenisSergeevitch/whales2human/pull/491#pullrequestreview-6436616574), A’s preceding opening had a longest gap of 164.5 ms before 1784 and 122.2 ms before 1917. Waiting that long would leave 71.3 and 16.8 ms respectively for travel beyond the direct route and reaction. Both March starts permit this alternative. These are reviewer-supplied gaps on the same encounters.

## Scope and replay

[Plan](../../experiments/regular-deadline-plan.md) 332e522a was exploratory. No fitting, threshold changes or holdout. From the repository root run
`python3 -I experiments/regular_deadline.py` with Python 3.9+. Check the three input rows against W03's first table and the rule against its regular opening definition (main 9fd51e07). The replay cross-checks the printed summaries against all 19 rows of [the W03 table](../../experiments/paired-starts.csv), reconstructing click two from lag minus margin. Both inputs derive from Sharma et al. with CETI and DSWP [S01](../../SOURCES.md#s01-dominica-dialogues) and Gubnitsky et al. [S04](../../SOURCES.md#s04-may-recordings). Original terms and versions remain in the ledger. The CSV is unchanged from 9fd51e07 (SHA-256 `72b11eed24a749b91aa6f5bf2cf1fbfd6a1a18118c57215a18b3b3ea4113f6a4`). This replays summaries without reconstructing raw arrivals.

W03 selected 19 pairs in five recordings. Three of four within 250 ms switched together versus none of 15 farther apart. The close exception 1796/1797 and 15 farther pairs are outside this necessary-condition test. All three selected pairs have both arrival times. Selection uses future outcomes. No absences were inferred from annotations.

We inherit March role marks and W03's manual separation of interleaved May calls. We did not verify echoes, missed clicks, motion or hearing at B. Abstain if assignments or paths fail. The 200 ms wait fails only if W03’s caller assignments and direct paths hold. A shorter learned expectation, a shared schedule or an onset cue remains possible. Even onset compatibility cannot establish that A led at the animals.

For [T02](../current/shared-rhythm.md), freeze B's expected return from its recent intervals and shared activity on new independently localized dates. At A's first click compare adding A's onset and pause against that forecast and within-bout shifted onsets. Include all eligible starts and covered nonreturns, scoring entry by 250 ms separately from form.

Related work on the same examples tests [the preceding call’s longest gap](https://github.com/DenisSergeevitch/whales2human/pull/36) and [waiting for click two](https://github.com/DenisSergeevitch/whales2human/pull/57). Here the timer comes from the entire allowed class of regular openings, independent of which regular pattern A last used.
