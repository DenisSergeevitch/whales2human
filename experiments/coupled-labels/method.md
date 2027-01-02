# How to carry one editing decision through several labels

## Joint support

For another study, supply [audit.support](audit.py) with one dictionary per independent editing block. Keys are tuples of the row numbers edited together and values are the four cell counts 00, 01, 10, 11 after recomputing **all** cues in the block. Pass every allowed alternative, including no edits. Assign unique row numbers across blocks. The output maps each possible pooled table to one witness. Call `limits` for both extremes. Keep separate studies or dates in a single block if they share a decision. Never take the Cartesian product of estimates that used the same editable row.

For example, a wearer series at times −2, −1, 1 and 2 spans a cue at zero. Splitting after the second click removes X and adds Y. A later series at time 4 would already supply Y. Two cues at 0 and 0.5 must change together. The [independent tests](check.py) reject the table obtained by changing only one.

## Searching many choices

All four steps below are post hoc.

1. [One cut](stress.py). A row ending before t cannot change either flag. A row beginning after t already supplies Y if one of its later clicks could supply it. An equal start is excluded by uniqueness. Connect cues sharing a potentially active row. Enumerate compatible edits within each component. For each table keep an assignment with the largest allowable minimum across its cuts. At any fixed spacing threshold the admissible tables are therefore known exactly.
2. Add tables across independent components. For the maximum, at a fixed number of X cases a table with at least as many successes among X and at most as many elsewhere dominates another even after adding any common remaining table. Keep all undominated states. Feasibility is monotone in the minimum spacing, so search the sorted gaps. [Budget search](counter.py) checks a data-specific invariant first. The number in 00 is constant within each component. At fixed edit count and 01 count, larger 11 improves the difference. Store the best 11 and its assignment. For a given local table discard needlessly expensive edits because the budget is an upper bound. Replay selected assignments directly.
3. [Many cuts](multiple.py). For each prefix ending at a segment boundary store the largest minimum gap for every attainable vector of flags over all local cues. Append every possible last piece, combine flags by logical OR, and take the lesser of the previous minimum and the new cut spacing. A wider minimum with identical flags can always substitute for a narrower one. Retain whole rows even when short. Compare against direct enumeration on lengths 1 to 12.
4. [Independent calculation](verify_stress.py). Here, after fixing contributions guaranteed by at least one series, at most one row per cue can still matter. The script checks this condition. Group the changes across all cues of that row before optimizing. Moving a success from X to the other group hurts both fractions. Of the useful edits, changing 10 to 11 is at least as favourable as changing 10 to 01. Check all budgets using as many of the former as possible. The program fails closed if these special properties do not hold.

## When multiple cuts are equivalent to one

For a given wearer row write down every (cue, flag) changed by one cut, considering that row alone. Cutting can only remove overlap and add starts. A set of cuts removes X wherever a cue lies between the two clicks bounding any cut, endpoints included, if X was originally present. It creates Y wherever any new piece starts within the window and Y was originally absent. **The set of changes is the union of the individual sets.**

If every two compatible cuts have nested change sets, any allowed partition has a largest change set containing all the others. Keep only that cut. The remaining pieces are long enough and the spacing across the retained cut is at least the previous minimum. Thus the same vector is attainable with a single cut, including when combined with contributions from other rows. This sufficient condition concerns attainable labels, not the number of ways to get them. It need not hold elsewhere.

[verify_many.py](verify_many.py) checks nesting and includes a counterexample. Among 6,049 pairs of candidate positions for the two-click rule and 3,406 for the three-click rule, none had incomparable changes. Of these, 4,192 and 2,244 were compatible. Separately, exhaustive enumeration over the 1,104 contributing wearer rows tested 84,947 and 10,084 within-row partitions including intact rows. Every distinct vector could be achieved at least as widely spaced with at most one cut. A relaxed cue-wise upper bound was reached by consistent edits, then replayed on the same data.
