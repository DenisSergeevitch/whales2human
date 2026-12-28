# The sw14_119 reference has 72 distinct selected pairs

[Plan](id-clocklag-plan.md) · [Code](id_clocklag.py) · [Component summaries](id-clocklag.csv)

For April 29, 2014, the exact, single-omission and interleaving searches all found the same 21 origins, reproducing [#1627](../theories/failed/broken-clocks.md) and [#3534](https://github.com/raphaelorlev/whales2human/blob/428d7b2b1f33cab9f8283542b01faa92f9d2f515/experiments/interleaved-clock/plan.md). The winning two-second band began at 1870.1711 s for a minus b. Five A start minutes reduced to three under the separation rule. This is one deployment date. Minute spacing cannot establish independence.

* The 34,648 A and 23,139 B elapsed times had zero within-list duplicates. Across 168 uses only 72 distinct matched pairs remained, with 72 marks per side and no conflicting partners. A pair appeared up to eight times.
* Joining windows sharing any mark gave seven components of 10, 13, 9, 15, 9, 8 and 8 pairs. Component median offsets ranged from 1870.1713500 to 1870.1735083 s. Within-component spans were 0.158–0.967 ms.
* Absolute elapsed-time errors had median 0.117 ms including 21 forced origin zeros and 0.142 ms excluding them. The largest was 0.842 ms. Tolerances of 1, 2 and 4 ms produced 21, 21 and 24 exact origins. The 2 ms rule screens the very residuals being summarized, and adjacent windows reuse marks.

## Outside the selected windows

Holding each component median fixed, **48 of 49** subsequent index-matched pairs were within 2 ms. Median absolute residual was 0.346 ms. Six components supplied eight successes each. The sixth contributed only one pair, a 15.651 ms miss, before reaching another selected mark. The stopping rule excluded seven of 56 possible positions.

The continuation rows are distinct on both sides. A separate local first-gap binary search with direct elapsed comparisons recovered the same origins. Splitting unique pairs at breaks in consecutive indices reproduced all seven block sizes and the 48/49 count. No full-search candidate was chosen using these continuation scores. However, the original all-offset search already scanned these lists, and the stopping point depends on which windows passed. Missing detections can disrupt ranks. These residuals combine propagation, recording and mark selection. They do not estimate unbiased jitter, identify emitters or provide a new clock.

## Replay

Credit to Tiago A. Marques and the original tag teams including DSWP for [S429C](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales). Use clall.txt from the linked supplement outside the checkout. The script checks its SHA-256, reads only the two tags' elapsed times, and writes aggregate component summaries. With Python 3.11, NumPy 2.3.5 and SciPy 1.17.1 run `python3 -IB experiments/id_clocklag.py "$INPUTS/clall.txt"`. The search was implemented locally from the pinned rules. No external analysis script is executed.
