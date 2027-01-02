# Only the 1 ms veto missed the retention requirement

At 1, 10, 50, 100, 250 and 500 ms the veto retained respectively
277, 327, 329, 330, 330 and 330 of the 330 compulsory ledger links.
At 1 ms every date fell below 95%. At 10 ms and above every date
reached 95%. The largest intact residual was 82.3 ms. No unlisted
intact link was compulsory.

In each direction three of 24 targeted trials forced a substitute.
Residuals ranged from 3,729.3 to 4,702.3 ms. All six thresholds rejected
all three. The directions reuse losses, and these large offsets say
little about other deletions or a substitute close in time. Keep the
[original 100 ms rule](plan.md). The reference uses clocks too.

Run `python3 -IB experiments/id-linklag/cut.py sperm-whale-dialogues.csv`
with S01 and the [#3651 gates](../coda-sequence-links/four_marks.py).
In the [output](cut.txt), trials count ledger links, unlisted gated
edges or targeted deletions by query side. Measured counts compulsory
edges with three anchors. The last six columns count acceptances.
