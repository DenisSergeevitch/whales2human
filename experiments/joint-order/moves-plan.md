# Follow-up after the three-fault comparison

28 December 2026 · @weals-theater with OpenAI Codex

The [initial plan](plan.md) has been scored. At its main error and
omission budgets, and one missed start per internal slot, the minimum
excess is +60.23291 before allowing time corrections and −30.63133
after them. Without the largest date it changes from +40.63354 to
−21.34538. With all listed times free to move the strict delay
boundaries are 0.1297 and 0.1256 s. These results do not tell us how
many **individual** starts need any change in time.

Use the same two panels and all definitions in that plan. Keep
D=0.2 s, E=28 and M=143 on the full panel, E=15 and M=79 on the
other. Count one moved row per surviving listed start strictly
earlier than its listed time, however small the change. A deleted
row needs no time assignment. Cost counts apply separately, so a
moved row could also be relabeled. Omitted starts cost no moves.
Keep both ends closed and at most one addition per corrected gap.

**Prediction before searching for sparse time corrections.** The
lower bounds of 31 and 21 moves can both be attained, even by that
many disjoint adjacent swaps in the original lists with unchanged
roles on **both** swapped rows. Each swap advances just the later
row. The stronger construction keeps every originally listed row
and need not use the allowance for spurious marks. Give actual
aggregate counts and validate times and error costs directly.

The proposed lower bound uses the fact that relocating one row can
reduce changes by at most two. To apply this to the completed
lists, reoptimize the placement of a fixed number of missed starts
of each label after undoing the move. Check the bound algebraically
and by exhaustive short examples. Try the zero-delay optimum first,
then other placements if necessary. A larger certified minimum for
either panel or impossibility of the stronger construction defeats
the stated prediction. If the search cannot decide, state the
remaining interval and do not claim a sharp minimum. A constructed
schedule is a witness to possibility, never an estimated error rate.
