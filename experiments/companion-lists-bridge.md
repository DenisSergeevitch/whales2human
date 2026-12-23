# T-860 · Can one completion bridge all disjoint lists?

The initial test gave 56.58% vs 68.48% and eight disjoint contrasts,
each with at least one anonymous row. These contrasts reuse files.
As a post hoc identification check, minimize the number of anonymous
rows reassigned jointly across the eight contrasts to make every
previously disjoint pair share some nonfocal code. Allow only existing
same-day same-unit codes, enforce each file's anonymous count, keep
the original contrast set fixed and do not assert any real assignments.
Report how many contrasts and dates remain if we instead drop both-file
comparisons with any anonymous row, and the original scores on these.
Neither check changes the primary test or identifies a companion.
