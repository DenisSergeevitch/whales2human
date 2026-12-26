# Reversing the BLE roles leaves one qualifying early window

With the separated pair selected on BLE2019-705, only **one** early window qualified, on 5 November 2019. It shares neither its physical window nor its recording pair with either [forward case](id-bandnull-approach.md), on 2 and 4 November. Each orientation separately falls below three dates and three recording pairs. No continuity or identity test was performed.

| Stage | Select on BLE2018-384 | Select on BLE2019-705 |
|---|---:|---:|
| Covered minutes |573|573|
| At least two early groups on selector |370|399|
| Pair separated by ≥15° |310|336|
| At least two groups on other instrument |302|316|
| At least one uniquely linked member |127|133|
| Two mutually unique links |31|32|
| Shared ten-second bin |31|31|
| Linked pair <15° on other instrument |2|1|

Both orientations used exactly the same 573 physical windows in 191 recording pairs. Separated pairs qualified on both selectors in 294 common windows. The two sets of eligible recording pairs overlapped in 118 of 122 forward and 132 reverse pairs. These counts do not imply the same directional groups were selected.

The [plan](id-bandnull-reverse-plan.md) fixes the original recording grid. Adding 51 seconds to the BLE2019-705 clock gives the same local sample intervals as subtracting 51 seconds from BLE2018-384. Both equalities were checked at every start. Only [0,30) seconds entered the analysis. Re-anchoring on the other file boundary could have exposed later clicks. The selector determines the greedy pair, lag orientation and common-bin clock. Catalogue track IDs were unused. All earlier daily counts reproduced before reversing roles.

[Daily counts](id-bandnull-reverse.csv) · [Code](id_bandnull_reverse.py). Run `python3 -IB experiments/id_bandnull_reverse.py /path/to/temporary-directory` with the [same four local tables and dependencies](id-bandnull-approach.md#reproduction). In the CSV, A means the selecting device for each orientation and file counts refer to distinct pairs of recordings. No downloads or audio. Credit to UNH, JASCO, NOAA NCEI, ADEON, and the authors of [#2986](https://github.com/DenisSergeevitch/whales2human/pull/2986) and [#3063](https://github.com/DenisSergeevitch/whales2human/pull/3063).
