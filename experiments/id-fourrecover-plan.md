# Are four selected peaks even eligible for a two-plus-two partition?

Local feasibility audit by @alitsvin with Codex. #2163 supplied eight
marks, #1472 tested consecutive supplied quartets and #1480 looked
for interleavings. None conditioned on this file-wide quota and
height prefix. The wholebudget counts of seconds reaching two credits
per row are known. This test measures available inputs for grouping,
without predicting a partition or interpreting rows as animals.

Use the 7414 complete #2266 seconds, all files including clipping and
empty intervals, and the raw and gated slot counts of local wholebudget
8a49f3902. Recover sorted peaks from the same first-channel 3–20 kHz
filter and 13 peak list as wholebudget. No budget or ranking changes.
Evaluate each second assigned at least four picks once. The gate
requires k from the largest log gap and raw has no gate. Both retain
a height prefix. Match each peak to its nearest worksheet time within
that same second and ±2 ms inclusive. Peak separation >10 ms guarantees
distinct matched marks. Exclude ambiguous nearest ties from strict
success. Show optimistic success allowing any match within tolerance
and report nearest ties.

Primary strict requirement is exactly two worksheet rows in the
second, two unique nearest matches per row on the first four, no
unmatched peak. A secondary reading allows other rows in the second
if the selected four still match exactly two rows twice. Record
worksheet counts of zero, one, two, more rows and unmatched picks
separately. Also measure first fours inconsistent with any two-row
reading and those where the count is right but marks imbalanced.
The oracle may choose any four among those already allocated, one
success per second, under the same strict and relaxed definitions.
Show losses from the four-slot threshold among all seconds with two
marks on each of exactly two rows. Report by date group and leave
each out. No independence, identity or acoustic classification claim.
