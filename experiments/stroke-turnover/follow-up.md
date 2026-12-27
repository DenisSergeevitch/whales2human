# Which removed moments matter?

26 December 2026 · exploratory diagnostic after the main fit, before
the following refits. [Original plan](plan.md) unchanged.

The same-moment prediction failed. Both shared gains were negative
(−0.0000395634 and −0.0002334423), with 12/81 late cues under each
reading. The published positive gain therefore disappears even without
revising a single sensor sample, when we keep only the common cases.
The planned condition for further label swaps was not met.

The earlier reading loses 14 cues (three late) and 521 controls (34 late).
Which omission suffices? Take the original fit on all 95 cues and 12,890
controls. Refit after dropping just the 14 cues, then separately just the
521 controls. A negative gain identifies a sufficient deletion in this
direction. If removing cues suffices, test whether removing just the three
late ones suffices, and report each single deletion among **all 14**.
No new spacing, selection, calibration or tuning. Repeat the two arm
deletions with the independent solver. These are influence diagnostics
using known outcomes, never prospective selection rules.
