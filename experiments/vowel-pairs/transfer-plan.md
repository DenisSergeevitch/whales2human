# A second comparison for 1691/1721

After the local check in plan 027bb4577, all 14 other eligible references
were a. Keep that failure. Before calculating cross-date distances, freeze
a different descriptive test on the same seven spent dates.

For each eligible 1+1+3 series, exclude its whole date and any other
series with the same wearer name. Require at least two training dates
that each supply both labels. Use only those dates. Average the first
three centered log spectra within each date and label, then average the
date prototypes equally per label. Use Euclidean distance on the resulting
three by frequency arrays. Ties abstain. No fitting on the target date.
Check both rows of the second pair against this fixed rule. Require
both correct, both correct dropping any training date with at least two
remaining, and balanced accuracy >50% across eligible labeled 1+1+3
series of the held date, excluding the four example rows. Report coverage,
confusion counts across other dates and isolated-only training as a stress.
A missing class or insufficient groups is inconclusive. This tests agreement
with sound-based labels on the same material, never semantic content.
The contrast may reflect recording conditions or dive state. No optimized
thresholds or reclassification of the failed within-recording comparison.
