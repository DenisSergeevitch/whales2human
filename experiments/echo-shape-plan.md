# Does a click train retain the shape of its delayed sound?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

T-972 and T-982 found multiple aligned peaks around S04 marks.
Can averaging a short history beat copying the most recent click
when forecasting the shape of the delayed energy at the next one?
We know earlier peak-selection results, not these comparisons.
Delayed sound can include other sources. No echo, source, listener
or path identity assumed. This tests acoustic persistence within
previously used recordings, not new encounters.

Use T-982's pinned 27 S04 files, sheet order, cross-tag screening
and zero-shift energy peaks. Require just the first five peaks,
at least 40 ms between them and complete analysis windows.
After each picked peak, sum squared 60 kHz integer first
differences in 17 nonoverlapping one-ms bins starting at +3 ms
and ending before +20 ms. Omit zero-total profiles. Normalise
to shares p indexed 3 to 19 inclusive. At +20 ms after the fourth
peak, retrospectively given eligibility, predict each fifth feature
by the median of the first four. Score absolute error. Controls
are copying the fourth alone, averaging the first four and using
the median history from the previous eligible row by start time
in the file (cyclic, negative control only). Require at least two
rows per file. No use of future positions as predictors.

1. Delay of largest bin, first on ties (primary).
2. Share-weighted delay mean.
3. Share-weighted delay standard deviation.
4. Lower weighted median delay.
5. Difference between lower weighted .75 and .25 quantiles.
6. Largest share.
7. Difference of two largest shares.
8. Absolute distance between those bins, earlier on ties.
9. Number of bins above uniform share.
10. Shannon entropy in nats.
11. Sum of squared shares.
12. Sum of absolute adjacent changes.
13. Count of strict interior local maxima.
14. Share after +12 ms inclusive.
15. Unnormalised third central moment of delay.
16. Sum of absolute share differences between eight mirrored pairs.
17. Sum of products of adjacent shares.

Equal weights per file within May 20 and 23 separately. Require
30 rows and two files per day. Retire comparative superiority if
any day shows a tie or loss against any control. To advance require
all gains also positive under every file omission and at the .025
quantile of 9,999 paired file bootstrap draws (seed 47017).
Otherwise unresolved. Report failures, a sensitivity removing
profiles with a PCM rail in the analysed differences and verify
independently. Two dates can share whales. No multiplicity
correction, causal inference or transfer claim.
