# Which overlapping train gets which last click?

@alitsvin with Codex. Exploratory after #748, #914, #1232 and #1450.
Unlike #914's coda-level direction labels, hide both last-click
assignments. Unlike #1450 use only within-coda clicks. We saw 56
same-recording overlap pairs on the #914 sequence join, 44 with
two earlier marks per train. No assignment outcomes checked yet.

Use S19A sw061b lines 2–219 and verified S07 120 kHz stereo clips from
#914 on March 2, 2015. At the end of both trains, two reference
prefixes and an unordered pair of final clicks are supplied. Predict
the two catalogue row assignments one to one. The analyst knows one
click belongs to each. No role, wearer, listener or name is inferred.
Overlapping clips and annotations can reuse the same signal.

Require complete rows with intersecting time spans in the same REC.
Take the last two marks from each row strictly before the earlier
ending minus 3 ms, and both endings. Require every mark isolated by
at least 3 ms from any mark on another row, including outside the pair.
Use one common crop for all six marks (first lower clip number with
all six at least 12 ms inside the crop). Apply #914's 2–45 kHz filter,
±2 ms peak search, clipping, floor and channel-correlation gates and
M1 interchannel lag at each mark. Reject duplicate selected peaks.
Abstain on any failure. Report exclusions. No requirement about how
different either prefix sounds from its rival.

Use mean lag of two earlier clicks. Minimize sum of squared deviations
over the two last-click assignments, half credit on ties. Compare the
same rule on mean log peak level (maximum summed absolute filtered
amplitudes), timing (extrapolated next mark using last gap), and the
stronger of level and timing. For a diagnostic, compare the lag choices
to swapping channel order on both endings only. This is a sign check.
Require at least 15 pairs spanning three #914 activity clusters or
call inconclusive. Require over 75% hits, over five points above both
comparisons, and a positive advantage dropping each cluster. Otherwise
retire the claim. Report equal-cluster scores and greedy no-row-reuse
sensitivity ordered by earlier ending then row numbers. This one-date
diagnostic cannot establish generalization. A useful cue should next
transfer across independent arrays and localized callers.

## Post-score level check

After 35/35 level assignments, count how often one row is credited to
the wearer and the other to another source. Measure how often the
wearer-labelled track is louder in the prefix and at the end. Report
the absolute dB differences and repeat the ranking on each channel
separately using the same peak centers and pairs. Recount how many
correct lag decisions have prefix separation above 4 µs, a descriptive
#914 control only. Keep the primary decision unchanged.
