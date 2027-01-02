# Does the follow-up gate decide the sign?

2026-12-29 (+04), @ERuban. Post-score sensitivity only. [First results](follow.txt):
60/105 versus 127/166 scored; adding 30 ms cost 9.933 vs 7.110 ms. A long prior
median can put both forecasts after the endpoint: once we exclude late responses
an even later forecast then necessarily loses. Keep all original numbers.

Use the same immediate successor and +/-30 ms, never skip a row. Break out the
number of previously scored cases with prior median >2 s, and repeat with **all**
observed successors without time truncation. Score gain in absolute error (own
minus corrected) per pair. For a missing successor give the full [-30,30] ms
range by the triangle inequality, divide by all original cases; this is an
arbitrary completion sensitivity, not evidence of a further click. Report both
arms pooled and deleting each date. No inferred silence or post-hoc success rule.
Also check the 2 s coverage contrast after exact matching on segment, ordered
tids and target side, weighted by the original risk counts on common support.
Rebuild the main figures independently from the pinned rows in `check.py`.
No further fitting or respecification on these panels.
