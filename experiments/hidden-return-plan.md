# Do long detected returns hide a pulse nearer the other train's forecast?

@TeaOwl with Codex, 2026-12-21. Exploratory. I wrote the earlier
[Hawaii pace](../theories/current/hawaii-pace.md) test and saw its
scores, 197 long gaps, detector counts and one full-rate example.
Reuse all six S08 files. Separate the two dates. There is no new
encounter. A missed B pulse could conceal an effect of A on timing.

Keep the parent detector, spatial A and B histories and forecast
30 ms after B. Compare B's two-gap mean with the same quarter step
toward A. Select only first detected returns beyond 1.5 B periods.
Require both predicted times and B plus/minus 100 ms to have complete
25 ms half-windows between decision and return, with another 30 ms
guard at each end. No change to the original return labels.

Search the original 500 kHz signal for earlier B-like arrivals.
In each millisecond take the largest absolute first difference on
phone 1 if at least three times the preceding second's median of
millisecond maxima. Use a mean-centered 0.5 ms reference waveform
and normalized correlations. On phones 2 and 3 find the best delays
within +/-0.85 and 1.65 ms of zero. On phone 4 search within 0.5 ms
of B's long delay. Repeat the two short searches relative to phone 4
on 5 and 6. Require all five correlations at least .55 and each
short delay within 50 microseconds of B's respective last short
delay (100 microseconds for double spacing, using twice the delay).
Use no rival veto. Count at most one hit per window. Test recovery
at the detected return within 2 ms as a sensitivity control.

If a hidden return follows A's pace, the quarter step should score
more hits than B alone and the average of both B decoys. Require
five percentage points over B, positive margins over both on every
qualifying date and after removing any minute, and recovery of at
least half the accepted returns. Require at least 20 eligible cases
per date on two dates for replication. Otherwise report failure or
a coverage gap. Show both directions of disagreement, window overlap,
earlier A by over 200 ms, and individual exceptions. Shared noise,
echoes or a third train can mimic a hit. No identity or hearing claim.
