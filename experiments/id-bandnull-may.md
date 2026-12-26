# The two May tags lack a time-matched rival for different clicks

**Zero of 4,458 strict opportunities** meet the time control in the two [S04](../SOURCES.md#s04-may-recordings) excerpts. The only candidate obtained by ignoring click position is already flagged as a possible delayed arrival. No spectral test was run.

## What links the recordings?

On May 20, 2018, the 15/19 and 16/21 excerpts from sw140a/b yield nine and thirteen unique timing links (111 mark positions). The [T-187 rule](third-pulse-views-plan.md) uses equal count ≥4, first-mark offsets within 10 ms of −1.19 and 18.275 s respectively, and corresponding gaps agreeing within 2 ms. Changing either offset by one second in either direction gives zero links. Requiring lag span ≤1 ms leaves seven and thirteen links (96 mark positions).

The linkage uses worksheet timing independently of spectral scores. [T-202](../theories/failed/sensor-shape.md) previously recovered the same 22 links and compared corresponding clicks. [Cross-phase](cross-phase-coherent.md) tested a fourth mark using these links. The offsets and annotations come from previously examined encounters. They cannot establish a direct arrival or an independently verified caller. Nine original links credit both wearers and two neither. Only nine strict links have exactly one wearer flag.

## Different-click support

For each query click, use its corresponding mark on the receiving tag as the local clock origin. Choose another index in the linked train and take the same index in a different row on that receiving tag. Compare absolute time separations within 10 ms. The rival must have equal count and a longest/shortest duration ratio ≤1.10. This check is retrospective and allows even unconfirmed rival rows.

| Excerpts | Strict links | Directed equal-count rivals | Also duration | Query / target index opportunities | Time matched |
|---|---:|---:|---:|---:|---:|
| 15/19 |7|75|45|1,098|0|
| 16/21 |13|272|272|3,360|0|

Even before the lag-span restriction, zero of 4,836 opportunities match. Dropping the index requirement **only as a coverage bound** leaves [four reused combinations](id-bandnull-may-events.csv) of B19 row 7 against A15 rows 7 and 8. All four pass the local 18 ms isolation and 2 ms unclipped window checks. None has a timing-linked rival on both receivers. The ledger repeats those combinations under the two lag-span screens.

The [arrival audit](arrival-review.md#could-an-entire-annotated-train-be-a-delayed-arrival) found all seven A15 row 8 marks 50.8–53.27 ms after row 7. Late peaks on B19 row 7 placed them within 2 ms. Whether this represents another call remains unresolved. Time matching would need independently validated overlapping trains on new receivers.

[Plan](id-bandnull-may-plan.md) · [Code](id_bandnull_may.py) · [Support](id-bandnull-may-summary.csv). Run `python3 -IB experiments/id_bandnull_may.py ../inputs` with xlrd and soundfile and the eight [pinned files](third-pulse-views.sha256) in ../inputs/S04. Credit to Gubnitsky et al., DSWP, CETI and Haifa. Exploratory audit by @alitsvin with Codex.
