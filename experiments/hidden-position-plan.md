# Which gap contains a hidden click?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

#586 distinguished edited openings from intact ones. #986 followed
the effect of two possible edits across halves of a call. Here one
edit is guaranteed and we must locate it. Knowing where the click
was hidden tests whether gap smoothness is a useful safeguard against
mistaking an ordinary long gap for a missed mark. No inference of
real missing marks, individual identity, response or meaning.

Take S01 and S02 separately as in #983, first seven marks, six
positive contiguous gaps, at least two calls per date. No training.
Both corpora have been used for other questions. Scores unseen.
For each call erase each interior click 2 through 6 in separate
trials, joining its adjacent gaps. Given the five visible gaps,
the reference picks the longest. Each alternative tries splitting
each candidate gap into equal halves and picks the least rough
resulting six-gap series. No access to the intact gaps during the
choice. Ties share credit equally within relative 1e-12 of best,
absolute floor 1e-14 after scaling by total visible duration.

Test 17 fixed rules. On duration shares and separately on their
natural logs, use the following eight summaries of roughness.

- Sum of magnitudes, sum of squares, and maximum magnitude of
  adjacent changes.
- The same three summaries for second differences.
- Sum of magnitudes and sum of squares of two-step changes.

The last rule sums absolute adjacent changes divided by the sum
of each adjacent pair. Report each rule's accuracy and its change
from longest, plus the 1/5 chance reference. Weight the five edits
equally within calls, calls within dates and dates within each
archive. Show effects by true position, sole reliance on edges as a
rival explanation and leave-one-date-out ranges. Check separately
after removing all S02 dates containing GAL or blank locations.

Require at least 30 calls on five dates. A nonpositive mean gain in
either supported archive fails transfer. Support requires positive
gains in both, every date omission, the no-GAL sensitivity and the
three interior positions combined in each archive. Also require
positive simultaneous lower limits from 19,999 paired date bootstrap
draws per archive with seed 4751, one-sided percentile 0.05/34.
Remaining cases stay open. Independently verify scores. This is a
measurement stress test on reused material with synthetic deletions.
