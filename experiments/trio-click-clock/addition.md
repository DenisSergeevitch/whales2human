# Additional check after the depth result

The depth screen failed on c. I saw that the nominal local click train
finishes within 1 s of the annotated end while the -7 s adjustment does
not. This suggested the following separate check of annotation alignment.
Do not use it to override the failed depth or identify a listener.

Use the same regular-click rule on each full list. On each tag compare
the last click of qualifying sequences to merged RC ends, and the first
click to RC starts separately. Use maximum one-to-one matches within
0.5 s, normalized by the number of annotated boundaries. Report
unrestricted annotation denominators including unmatched portions.
Omit c's +/-600 s on both lists. Use #2960 minute midpoint for halves.
Compare the original clock against the fitted depth shift and all
nonzero integer shifts up to 30 s either way. Repeat at 0.2 and 1 s.
Report the closest peak and how many boundaries support it. If zero
beats every displaced clock for endings on both halves, this favors
the printed annotation clock for c relative to the -7 s proposal.
Adjacent boundaries share data. No independent significance test.
For the target, report the signed last regular mark minus cue and
the status of the next mark (same pace, faster, longer gap or missing)
on the printed clock. Never equate the last click with action onset.
