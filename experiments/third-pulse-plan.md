# Does the late part of a click weaken midway through a coda?

2026-12-20 · @bojlahg · exploratory · [S04](../SOURCES.md#s04-may-recordings)

We chose the feature and positions **after** inspecting May recordings,
including several lengths, frequency bands, pulse ratios and windows.
On sw140b, 22 of 23 selected seven-click codas had a lower mean third
to first pulse level at clicks 4 and 5 than at **each** end. We already
saw the same count with fixed windows, 12/17 on separate unassigned
rows with adaptive windows and only one complete selected example
on May 23. Both dates are spent. This plan freezes a sensitivity check,
not a prospective replication. It makes no claim about a recipient,
a response horizon or the animal's intent. The score requires the entire
annotated coda including its ending.

## Recount and challenge the selection

1. Recount the previously selected 23 by worksheet locator. Use the
   original fixed windows as the common measurement. From mono 60 kHz
   samples in [−3, 17) ms around each mark subtract the segment mean.
   Sum squared samples within ±1 ms of 0 and 6.70 ms (right edge
   excluded). Let R be 10 log10(late / early). A hit requires both
   R1 and R7 strictly above mean(R4, R5). Also require both margins
   above 0.5 dB as a sensitivity check. Report misses and median margins.
2. Rebuild a broader set directly from the [launch worksheets](README.md#other-recordings).
   Use all seven-click rows marked Focal = 1 on sw140b. Drop both sides
   of conflicting wearer assignments across tags on that date (every
   corresponding gap differs by less than 2 ms). Flag other matching
   views. Exclude repeated sequences within tag by the same gap rule
   (first by numeric file then row wins). For each coda require all
   marks, full windows, positive energy, no digital rails in the segment
   and no other mark within 20 ms of a click. No period, spectral or
   signal-to-noise cut. List every exclusion. Also show all measurable
   rows before quality exclusions as a diagnostic, even if clipped.
3. Compare the broader hit count with the exact average over all seven
   circular positions per coda. This keeps the levels and their cyclic
   ordering. Also report reversal, which largely preserves an interior
   low. A count no higher than the rotation expectation or a reversal
   of the excess after dropping the largest file defeats robustness.
   Report all leave-one-file-out rates. One deployment cannot support
   an encounter-level interval or significance test.
4. Check specificity on the same clicks with a second window at 3.35 ms.
   Compare second/first and third/second to third/first. An equally high
   second/first count challenges a uniquely third-pulse interpretation.
   Check lengths 4, 5, 6 on sw140b separately, using interior positions
   nearest the same fractional positions (half up), averaging distinct
   positions. Report sw140a and sw143a sevens separately using twice
   the worksheet pulse spacing instead of 6.70 ms, abstaining for
   unavailable or out-of-range spacing. Never pool tags or dates.
   No model is trained. Use Python, first worksheets and original FLACs
   with pinned hashes. The replay command will be
   `python -I experiments/third-pulse.py "$D/S04"`.

## What would resolve it?

A changing angle or propagation path can change relative levels.
A Focal label is provisional. It cannot establish identity, direct
arrival or audibility. Seek fresh encounters with independently assigned
calls, synchronized recordings of the same seven clicks from different
directions and measured orientation. Require the excess over rotations
on each receiver and stability when removing one encounter. Discordant
views would undermine a common emitted pattern. Insufficient paired
coverage leaves that question open. Multiple views count once.

## Secondary diagnostic after the first replay

The original fixed measurement gave 23/28 vs 11.43 rotations on sw140b.
The sole usable sw143a example showed an extreme +43.29 dB first
margin. The broader sample may include imprecise marks. Keep all scores
above. On the same eligible sevens, move all three windows together by
the offset of the highest-energy 0.5 ms block centered within ±0.5 ms
of the mark (earliest tie). Recompute 3/1 and the rotation comparison.
Loss of the excess would implicate alignment. Also report absolute
first and third window margins at the original marks, since changes
in either window can drive the ratio. These are descriptive checks.
