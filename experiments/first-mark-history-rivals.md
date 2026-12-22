# Does a later pulse check identify a unique first pulse?

Final post hoc audit of [the timing check](first-mark-history-check.md).
The a15 row 18 miss passed all three later tests. Four of nine
unverified queries also passed, including a15 row 9 with no B row start
within 1 ms. This invites an erroneous inference of a missing label.
The primary and all previous scores stand.

For all 25 A queries enumerate local maxima inside the original ±10 ms
search. A candidate is the earliest largest absolute sample in its own
±0.5 ms neighborhood. Require each of the first four projected A marks
to beat all eight nearby displacements as previously defined, with
the same candidate lag throughout. Include the first in this screen.
Report the number of searches with any accepted peak, and with two
accepted peaks separated by **more than 2 ms**. Those two cannot both
be within 1 ms of a single time. Also count cases admitting an accepted
peak more than 1 ms from a known reference, and cases with an accepted
peak within 1 ms of it. This is a test for ambiguity, never a replacement
finder. Report the strongest counterexample if present.

For unverified queries, at the original maximum count how many of the
four projected marks come within 1 ms of any worksheet click on B, and
how many share a single B row. Inspect rows 9 and 14 in a15 even if
the peak fails this check. No threshold changes or declaration of new
calls. Unknown coverage, mismatched grouping and multipath remain.
