# What if only one matched mark is genuine?

27 December 2026 · after the [primary score](output.txt), before this calculation.

March's 56 mutually unique windows still give a conflict at the mark level. Keep the primary abstention and the April result. Without choosing a preferred match, assume **at least one** distinct pair among each date's earlier matches represents a common emission under the original timing model. Ignore all others. Compute the union of single-pair intervals using both original caps, first and tenth click. Print the outer endpoints, which suffice to test strict order, and the number of unique A and B marks. This allows wrong matches even in the middle of a sequence. If no pair is genuine there is no bound. Also print the smallest and largest possible reference-relative gap with a constant clock and no timing errors, taking the union over possible true pairs. With all other matches wrong, either endpoint gives a timing witness.

For a concrete stress at both caps report the least first-mark lead over all single-pair choices after subtracting U, and the latest possible B start relative to A's tenth. Preserve the two full earlier comparisons, reversed-gap controls, all omissions and later-only scores. No selection using departure time, expected sign or nominal gap.
