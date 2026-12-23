# Does a reciprocal spectral match reject a missing path?

Follow #1608. Keep its non-overlapping early and late summaries,
at least two late candidates, no timing links in the decision.
The early pool includes every AMAR384 track with five marks at
seconds [2,7). Require two such tracks for reciprocal decisions.
For each query choose the nearest late AMAR705 median spectrum
in RMS distance, with at least two candidates and a distance at
most 0.8 times the second nearest. Require the same property in
reverse among all early tracks. Zero runner-up fails. Unlike
#1608 this does not use a threshold learned from other dates.

Remove each correct late track in turn and recompute. Explicitly
flag original lists of size two where removal forces abstention.
Compare one-way ratio alone, reciprocal without ratio, fixed
peak level instead of spectrum, and spectrum 50 ms earlier.
Report all #1608 queries and the supported subset with at least
two early and three late tracks. On that subset require at least
90% agreement, 30% correct of targets and at most 5% masked
issues separately on the 14 transfer and 46 #1631 interior file
pairs. Report dates, repeated file-track combinations and guarded
support. Conditional agreement with offline timing links only.
