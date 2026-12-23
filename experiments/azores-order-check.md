# T-630 Checks after seeing 28 pairs and 27 overlaps

Test the secondary coincidence count. A global shift can destroy
a shared dive phase. Compare to the exact convolution of per-panel
counts for all offsets from 21 through 60 pixels in either direction
with the same wrapping and rematching, then for all nonzero offsets.
Also couple the two day-222 shifts by equal signed pixel offset in
the local check. Pixel offsets need not agree in real time.

An orange symbol or JPEG boundary might create dark ink. Remove
every A pixel within a square of radius two pixels of any orange
pixel before grouping. This also discards legitimate overlapping
crosses. Repeat the primary radius and both exact controls. Inspect
the only separated pair visually. No change to the order rule.
