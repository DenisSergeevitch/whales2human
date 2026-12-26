# How often does a displaced BLE waveform reach a real review cutoff?

Post hoc stress test. #2327 ranked displaced scores separately at
fixed volume. Lagbias applied natural thresholds to *masked* calls.
#2324 checked missing B marks on a different grid. Here compare all
originally issued timing calls to wrong-time windows at the original
file cutoff. Distinguish windows containing another detection and
wholly unmarked searches.

1. Reproduce channel 2 winners on the 244 transfer and 78 interior
   timing calls. Freeze the lowest retained key (score, earlier time,
   earlier query index) at floor(half) per file. Apply without refilling.
2. Keep the timing winner and A cut fixed. Move the B prediction by
   both signs of 125, 250, 375, 500, 625, 750, 875 and 1000 ms, no
   wrap. Use identical 160-frame Pearson cuts and ±160-frame maximum.
   Require full context. All displaced cuts stay inside the 20 s block.
   Reproduce the published ±500 ms scores wherever available.
3. For each displacement classify the ±160 gate as pooled SW mark,
   else dense ungrouped channel 2 peak, else neither. Use #1631 dense
   marks on transfer and replay #1615 on the five interior B files.
   Also require neither detection across the entire searched waveform
   (−192 through +287 frames) for a strict empty-cut diagnostic.
   Where a pooled mark occurs, record whether one belongs to the
   winner's linked B track. Never use detection status to choose shifts.
4. Report pass counts and denominators per shift, file, date, and
   panel separately, and queries with at least one passing displacement.
   Show how many distinct detection events are reused at passing
   centers. Flag overlap with another query's unshifted B waveform
   support. Also show rates averaged over queries within file, then
   files within date and dates equally, excluding empty strata explicitly.
   This is a deterministic stress panel of related cuts and repeated
   click trains. A displaced match need not be random or false, and
   a blank detection list does not imply silence or source absence.
