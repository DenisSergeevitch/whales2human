# How long after the first 16 IPIs can a 128+ query be admitted?

Use the original #1441 offline selector and the 20 aligned sessions
in sourceledger. A minimum of 128 retained measurements is a future
eligibility condition on a score from the first 16. Measure the extra
recorded time from the end of the coda containing measurement 16 to
the end of the coda containing measurement 128. Use TsTo and Duration
within each deployment, never TagOnTime across tags. Use a running
maximum end time for overlapping codas. Flag decreasing starts or
gaps across REC changes. These are elapsed spans, not durations of
continuous surveillance. No inference of processing latency.

Show how many of the 19 eligible at 16 reach 128 within one minute,
ten minutes and an hour, and how many never reach it in this table.
Report each 128+ supported return separately. Holding earlier galleries
and photo-free comparisons fixed, count correct and erroneous singleton
suggestions among the sessions meeting each deadline. Treat unmet
deadlines as withheld. Compare with issuing at 16 without the future
condition. Do not select thresholds. Offline cross-tag dispute filtering
and labels still use information unavailable in real time.
