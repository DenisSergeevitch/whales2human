# Does a second fit recover early switches without relaxing support?

2 January 2027 · The first [development scores](noise-results/dev.csv)
met 12/16 on B19 but missed it on B21 (11/16). Four B21 misses had
two clean odd votes before the swap. One had only one. Freeze the
following revision before inspecting any new case.

Retain the first classification when it finds a switch. For a missed
case split the qualifying templates into the same even and odd folds.
Require at least six per fold, both absolute scores ≥0.05 and exact
agreement on sample delay and polarity. Test each template against the
other fold's delay. Apply the same coverage and direction thresholds
to the union in time order. Reversal alone is eligible for rescue.
Each second votes once. Cross fitting shares signal history and is
not independent replication. This produces a single-channel signal
warning only. Never promote a clock estimate, clear a clock warning or
infer that a particular whale produced the sound.

New cases on the same recordings. In B take delays 73.5 and 134.25 ms,
cut at 40% and 60% of the earlier overlap respectively, 2 s crossfade,
weak/strong ratios 0.2 and 0.35, both directions, added noise at 0.2
and 0.4 times the RMS of the unedited B including low frequencies.
Two noises per case: independent Gaussian float32 at the stated level
and the same draws smoothed by a length 7 unit box (same mode, zero
padding) then rescaled to the stated RMS. Use default_rng(5644+i) on
each B recording i=15 or 16 for a single base vector. For each of the
64 swaps compare a steady mix starting in the same orientation and a
steady mix with an insertion or deletion of 200 ms at the cut (positive
in the early-to-late cases), no dominance change. Apply noise after the
splice. Keep the same realization from file start. Assess the signed
delay within 1 ms and require the true cut to fall inside the reported
interval separately. Target at least 75% signed hits on each pair,
and at most one false switch across 128 controls. No claims of timing
precision or independent field rates. Keep the first detector beside
the revision and report missed and wrong signs. No waveform leaves memory.

Implementation note before scoring. The fresh noise bank extends 12,000
samples beyond B for insertions. Normalize smoothed noise once over
the extended bank. Gaussian noise uses its nominal standard deviation.
