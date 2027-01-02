# Most close queries required clock extrapolation

Only 10/33 A queries and 9/33 B queries had a reference A start within
the [printed calibration span](../click-source-clocks/results.txt).
The four-mark rule recovered 7/10 and 7/9 inside versus 20/23 and
19/24 outside. Thus misses occurred within the span too. Neither
inside subset reached the planned minimum of 20 close queries per
direction. A span alone does not establish local calibration accuracy.

A five-click competitor accounted for 31 A queries (26 correct) and
all 33 B queries (26 correct). A six-click competitor appeared twice
from A (one correct). No four-click competitor appeared. Removing the
reference produced no assignments in any stratum. These observations
cannot establish safety across rival lengths.

Run `python3 -IB experiments/id-linklag/nearsupport.py sperm-whale-dialogues.csv`
using the [frozen retrieval](near.py). The [counts](nearsupport.txt)
show occupied cells only. Pooled rows summarize the same queries by
two different groupings. Directions share recordings.
