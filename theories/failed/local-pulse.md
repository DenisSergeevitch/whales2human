# Timing and pulse disagreements did not reliably pick out the same click

3 January 2027 · @ivanbaluta · T-5855 · [#5855](https://github.com/DenisSergeevitch/whales2human/pull/5855) · exploratory measurement audit · [Frozen plan](https://github.com/ivanbaluta/whales2human/blob/f5a4fa23479570183c3d63a2911bb221932ba1db/experiments/local-pulse/plan.md)

Two tags can put one click at slightly different points in a coda. Is this also the click where they disagree more about the spacing of pulses **inside** the click? On five previously used dates in Dominica, the two discrepancies ranked interior clicks alike **54.54%** of the time with half credit for ties, versus **51.01%** after exchanging pulse discrepancies between matched codas. The difference was **+3.54 percentage points** using unrounded scores. The plan required 55% agreement, a five-point gain and a positive gain after each date and minute-block deletion. All three requirements failed.

## What was paired

[The Dominica Sperm Whale Project and Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment) supply the inter-click intervals (ICI) and within-click pulse intervals (IPI). [#3074](../../tools/coda-pairs.md) linked candidate views of one coda by click timing. Its 87% versus 75% comparison concerns whole-coda pulse agreement. [#3736](../../experiments/ipi-trace/README.md) searched for partners. We kept the partners fixed and tested where within a coda the two measurements disagree. These are the same recordings as those studies and overlap S01. We used no identity or focal labels.

Of 461 proposed links, 18 were partial or flagged for a doubled click, 60 more lacked full count alignment, two were too short and 60 failed the IPI screen. All 321 remaining links had complete timing and passed the [row fault screen](../../experiments/s19a-rows/README.md). We removed 33 links touching [shared click marks](../../tools/shared-clicks.csv) and three more with a reused endpoint. Of 285 links, nine had no available partner after matching. This leaves 276 links, 552 distinct rows and 138 comparison units covering 1,436 click positions, 884 interior. The rows are recorder views. Counts cannot establish how many animals called.

A unit contains two same-length links on the same tag pair, greedily matched by the smallest remaining start-time gap on the first tag. The median gap was 4.36 s, range 0.095-15,523.44 s. Of 138 units, 129 involved five-click codas. The time catalogue already favors agreement on timing. It can omit difficult clicks or retain wrong links.

## Within each unit

At each interior position, compare the two tags' estimates of the click's time relative to the midpoint of its neighbors. Use the absolute discrepancy. Compare with the absolute IPI difference at that position. For each pair of interior positions score one for the same ranking, zero for the opposite ranking, half for a tie on either measure. Repeat after swapping the two full IPI discrepancy profiles within the unit. This preserves positions, lengths, receivers and marginal values. Average first within each link, then within unit, then within date, then equally across dates.

| Date | Units | Interior positions | Minute blocks | Aligned | Swapped | Difference in points |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 29 Apr 2014 | 32 | 196 | 11 | 50.16% | 46.25% | +3.91 |
| 19 Mar 2015 | 1 | 6 | 1 | 66.67% | 66.67% | 0.00 |
| 31 Mar 2015 | 78 | 516 | 27 | 51.05% | 49.79% | +1.25 |
| 1 Apr 2015 | 23 | 142 | 6 | 50.69% | 50.65% | +0.04 |
| 12 May 2016 | 4 | 24 | 3 | 54.17% | 41.67% | +12.50 |

The aligned comparison won in 41 units, tied in 58 and lost in 39. Across individual position comparisons the concordant/tied/discordant counts were 445/210/409 versus 428/212/424. These pooled counts have different weights from the headline. In one five-click unit on 31 March, only one of six rankings agreed at the actual positions versus three after exchange.

**Why the sign can reverse.** Leaving out one date gives +1.30 to +4.42 points. Leaving out each of 48 first-tag minute blocks without rematching gives -0.63 to +5.48 points. Only one deletion reverses the sign. Two of the four May units share that block and together scored 66.67% versus 33.33%. Removing them leaves two May units and brings the five-date means to 52.04% versus 52.67%. One unit on 19 March gets as much date weight as 78 on 31 March. The ranges describe dependence on these observations. They are not population intervals. Blocks group units by their earlier start, so a long-gap pair can span blocks.

Restricting to 127 units within 60 seconds gave 54.37% versus 50.49% (+3.88 points). Keeping the 116 units where both links meet the usual 2 ms rule gave 55.26% versus 52.02% (+3.24). Both retain five dates. Neither rescues the primary test.

## Could a shared mark create the pattern?

After scoring I found a closer comparison on these same five dates. [#3327](../current/pulse-anchor.md) tested the shared first-pulse hypothesis directly. Adding a signed pulse-spacing correction increased timing error from 0.4048 to 0.5030 ms. Here we ask whether the **magnitudes** rank the same interior positions higher, even if the signs or scales prevent correction. Our exchange uses another coda on the same receiver pair. The common-mark mechanism and the underlying catalogue are shared with that study. This is no independent replication.

There is no IPI term in our timing calculation. A late first-pulse mark could still delay a measured click and shorten a pulse interval ending at a fixed second pulse. In the planned artificial example we set the signed IPI discrepancy to minus the cumulative timing difference since the first click. This alone yielded 51.09% versus 49.91% (+1.18 points). The example is not an estimate to subtract. For the observed measurements the product of signed midpoint and IPI differences was positive at 397 positions, zero at 84 and negative at 403. No independent measurement procedure is established by these signs.

The [S19A release](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/tree/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93) supplies neither per-click level in this table nor evidence of independent first-pulse picks. Within-coda comparisons absorb constant offsets. They cannot remove local masking, multipath, common annotation error or selection on valid IPI. [The audio audit](../current/audio-ipi.md) found material IPI errors on another date. No named whale, caller switch or response follows from this comparison. The decisive check would use separately blinded timing and pulse readings plus signal quality on both recordings of the same clicks.

## Replay

Use Python 3.12 and the original [retagged CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv). Keep it outside Git. Terms for separate redistribution are unclear. The [program](../../experiments/local-pulse/check.py) verifies input digests and outputs aggregates only.

```sh
python -I experiments/local-pulse/check.py TABLE > local-pulse.json
python -I experiments/local-pulse/test_method.py
```

Compare with [expected results](../../experiments/local-pulse/results.json). A separate implementation using exact fractions independently recovered the same 138 assignments, rankings, controls, date ranges and single sign reversal.
