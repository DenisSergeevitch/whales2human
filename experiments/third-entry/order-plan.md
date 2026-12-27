# Was the new number really third?

25 December 2026. Exploratory follow-up after [score.txt](score.txt)
and the independent recount. The eight matched first entries gave
−43.29 points while thirteen returning numbers gave +21.93. These
are different blocks. FORK supplied three first entries in a single
block, so at most one of those can be the third number of that block.
No change to the original decision rule.

1. For every eligible start count all distinct previous Focal=0
   numbers in its block, excluding t, with no time limit. Restrict
   both arms to exactly one such number with no unknown Focal in
   that whole prefix. This lets a repeat precede the first third
   number, but never follow it. Count by date on FORK, all and
   excluding FORK. Retain the local seven-second history and all
   original rules. Also score later first numbers vs repeat when
   at least two other numbers were already present.
2. For the eight matched first entries, compare with repeats
   strictly before and strictly after separately, including
   unknowns when computing bounds. For both directions separately,
   for each first take the nearest repeat by start in its block
   without skipping unknowns, break ties by CSV line. Count wins,
   losses, ties, missing and no such repeat. Repeat requiring
   >11 seconds between starts to avoid sharing windows. Reuse
   allowed. Earlier controls condition on reaching a later entry.
3. Restrict first and back separately to blocks containing known
   cases of all three arms. Compare first with back directly and
   each with repeat. Use the original two-arm weights, then the
   same weight 1/(1/n1+1/n2+1/n3) across these contrasts. Remove
   each date and report FORK separately. Count target and comparator
   cases by date. Check whether the negative direction survives
   removal of a single first observation and flipping one known
   first or repeat outcome, separately for our score and FORK.
4. Compute the exact fraction of independent cyclic shifts at
   least as negative as observed using the announced rotation
   comparison, all and FORK. This is a diagnostic, not a p-value
   for the biological hypothesis. Entries have privileged positions
   and there is no reason to assume exchangeability.
5. Check the history length itself. Among the original matched
   first entries and repeats count cases at least seven seconds
   into the block and those sharing follow-up with another case.
   Report third-number support when both A and B already have
   at least two marked starts in history. This checks how often
   calling it an established conversation is defensible.

Replay with `python3 -IB experiments/third-entry/order.py "$D"`.
