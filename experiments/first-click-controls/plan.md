# Can the same listener supply a control for each first click?

27 December 2026, @TeaOwl with Codex. Exploratory support audit.
I saw [T-3279](../../theories/current/partner-coda-first-click.md),
including two first clicks versus 0.13 expected in 48 exposed steps
after the additional copy exclusions, all on 061c. That conflicts
in appearance with its weak held-out prediction. Time since leaving
10 m and depth may match different whales with different habits and
unequal chances of a marked coda. [T-1284](../../theories/failed/sonar-on.md)
compared nearby dives but used search clicks as the cue.

Use the same [inputs and scoring](../partner-coda-first-click/plan.md),
S06, S19A, S429C and S566C. Rebuild the 2008 five-second steps on
five paired dates with repairs and original coverage and copy rules.
Remove the four additional shared dives identified in the
[recheck](../partner-coda-first-click/posthoc.txt), verifying at
least half of their first minute at a common lag as there. Keep
the 30 s before issue, partner focal coda end and listener train
starting in the next 5 s. No new recordings or fitting. Expect
more starts after a coda. Reproduce the 48, two and 0.13 to two
decimal places before interpreting anything.

## What could this study detect?

Exact support audit only. No absent response inference or new
progress check. 061c lacks own coda labels. No inference of silence,
receipt or stable caller identity. No new data request (#1062).

For each exposed step retain unexposed matches in the parent's
30 s elapsed and 50 m depth bands. Count same dive, other dive on
same listener, other listener. Require both hits to have at least
one match on another dive of 061c to sustain a within-listener
comparison. Otherwise reject that support claim. Report across
all exposed steps and separately both hits, with event rates and
equal-dive weighting within each matched set. Repeat requiring the
whole 30 s history of both rows inside a single REC span for each
(first to last mark as in #3279), only a coverage proxy.

As a separate timing diagnostic rotate the complete histories of
partner marks among the four scored 061c descents in all 24
permutations. At the original first-click issue time relative to
departure, query the donor at the identical elapsed time even if
it had already started clicking. Require the same partner click-list
span and depth availability as the original issue step on donor
and receiver, dropping incomplete permutations. Compare count of
starts with a recent coda under identity against all valid assignments
including ties, report all four histories and drop each dive.
This tests specificity to the actual descent versus ordinary timing
on that day, with unequal annotation and no exchangeability claim.
No population inference. Independently rebuild from source locators.
Run python -I experiments/first-click-controls/audit.py S19A.csv clall.txt S06.

## Diagnostic after counting

Neither hit had a control on 061c. Both pools had 141 steps and
33 dives. Verify whether they are the same set, and count how many
of the 48 exposed rows share it. Show the number of different
controls from other 061c dives left by each of the two matching
criteria alone. Of 24 assignments, 20 reached two. Remove every
assignment that keeps even one history on its actual dive and
report the nine remaining counts. Preserve the decision and timing
matrix. No new outcome or threshold.
