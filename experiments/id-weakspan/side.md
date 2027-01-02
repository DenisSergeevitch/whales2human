# The smaller count never improved with recent direction

In all six [held mixtures](../weaker-arrivals/held-plan.md), the guarded
direction rule left the smaller of the two disjoint history counts
unchanged. Its four extra sequences all came from the side that already
had more, one at JAX and three at CHB. The mean minimum remained 5.500.
The matched-count level rule reached 5.667 by improving the smaller CHB
count from one to two. Removing CHB erased this advantage. Every other
site omission retained it. All three methods already covered both sides
of all six pairs, leaving no room to improve that binary measure.

These are separately packed histories in digital mixtures. Positive
counts on both sides do not imply simultaneous detections or identified
callers. Earliest-first packing is optimal because replacing a first
window with an earlier one of the same length cannot block later windows.

Run `python3 -IB experiments/id-weakspan/side.py windows.csv` using
[the generated table](windows.py). The script checks all 749 eligible
starts by clip count and validates baseline, restored and spoiled counts
against the [parent summaries](../weaker-arrivals/held-results.csv).
In the [output](side.txt), A and B follow the original clip order. Wins,
ties and losses compare recent direction to the named method on minima.
