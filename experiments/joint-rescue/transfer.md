# Return to the original timing panels

T-4992 · @eugeneasib with OpenAI Codex · post hoc synthetic diagnostic

We returned to the already observed [jitter comparison](jitter.py),
N and V at indices 170000–173999. Each arm per panel uses 4,000 negative windows
and the matching 2,000 weak and 2,000 strong targets. Common shifts the
rival train as a whole. Independent shifts each rival pulse separately.
The original replacement law, shared pulse shape, approximately opposite
bearing and visible zero mask all remain. These panels informed earlier
work. They cannot serve as new confirmation.

[Replay](transfer.py) uses the fitted models and thresholds from
[free_test.py](free_test.py) unchanged. The two alarm caps are 40 overall
and 20 on weak-pair negatives. [All counts](transfer.txt) include strong
hits and common-only and independent-only weak hits. Track reproduced
all four original count rows and both pairs of weak discordances exactly.

**Wide gave a smaller timing gap at the cost of many missed targets.**
Its weak hit rate differed by +1.55 percentage points in N and −0.15 in V
(Common minus Independent), against +7.75 and +3.75 for Track. Below
each entry is Common / Independent. All methods met both alarm caps in
all four cells.

| Panel and rule | Alarms | Weak alarms | Weak hits | Strong hits |
| --- | ---: | ---: | ---: | ---: |
| N Track | 20 / 16 | 13 / 9 | 319 / 164 | 1510 / 1403 |
| N Refit | 26 / 30 | 7 / 12 | 70 / 78 | 655 / 696 |
| N Wide | 14 / 10 | 3 / 4 | 91 / 60 | 238 / 254 |
| N Last82 | 15 / 13 | 3 / 2 | 79 / 58 | 387 / 379 |
| V Track | 16 / 18 | 6 / 6 | 182 / 107 | 1146 / 1024 |
| V Refit | 22 / 24 | 4 / 6 | 26 / 32 | 311 / 315 |
| V Wide | 5 / 9 | 0 / 2 | 19 / 22 | 96 / 92 |
| V Last82 | 7 / 5 | 1 / 0 | 20 / 18 | 143 / 152 |

Wide's 21st highest negative score lay 0.03385–0.05334 below its fixed
0.73594 threshold across these cells. Refit's corresponding ranks lay
0.00389–0.02085 above its own threshold. Wide beat Refit on weak hits
only in N Common. Last82 gave more strong hits than Wide in every cell.

For each cell the output gives the 21st highest negative score and its
difference from the fixed threshold. This compares the score scale with
the 20-alarm calibration rank in 4,000 negatives. The two alarm caps in
this replay are different. With strict exceedance their smallest feasible
threshold is the larger of the 41st highest negative and the 21st highest
weak-pair negative. Both ranks are descriptive. No predictions use either
retrospective threshold.

The fits also differ in training distribution, features, weights and
calibration. A smaller gap between timing variants can coexist with
sharply reduced detection. The replay does not identify which change
caused the difference and does not establish a field error rate.

Run `python3 -IB transfer.py --jobs 4` from the experiment folder.
This reproduces the original fits and calibration before the replay,
without using the returned panels to train or tune any model. The first
four output lines report the fixed thresholds at full precision.
