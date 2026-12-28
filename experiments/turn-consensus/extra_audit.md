# Checking the extra-edit thresholds with a single rival

[Question](extra.md) · [Independent search](extra_audit.py)
· [Results](extra_audit.txt) · [Field reader](audit.py)

Use Python 3.12 from this directory with assertions enabled and
`D` pointing to the same pinned files as in the [field audit](audit.md).

```bash
python3 -IB extra_audit.py "$D" | diff -u extra_audit.txt -
```

For any history, the gain against the better fixed rival cannot
exceed the gain $g_U$ against always choosing U. We maximize $g_U$
alone and reconstruct one history attaining it. If the same history
does at least as well against V, both bounds meet.

## Computing the ceiling

Only windows predicting V contribute to $g_U$. Each contributes

$$
[W=V]-[W=U].
$$

Fix one partial pairing of the observed alphabets for the entire
block. For each connected group of overlapping windows predicting V,
enumerate every assignment of the two equality bits per window.
Merge positions required to agree. Reject a pattern if a required
inequality occurs inside a merged class. The remaining problem is
to name each class as cheaply as possible.

A class saves one edit for every occurrence of its chosen name on
either view at any position in that class. Try the most frequent
available name in each class. This bounds savings from above.
If two classes required to differ choose the same name, branch on
which one loses that option. Every legal assignment is in at least
one branch. If a class uses a name absent from both views at all
its positions, it saves nothing and can take a fresh private name.
This preserves every required comparison and permits arbitrary
additional labels.

Keep the minimum cost for each possible $g_U$. Sum over independent
groups within a pairing and fill positions outside them at their
lowest cost. Compare across all partial pairings, including those
costlier than the original optimum. Combine blocks by maximizing
the weighted sum of $g_U$ at each total cost. For tied choices use
the larger witnessed $g_V$ when available. Every selected example
is rescored with both rivals.

## Reading the check

The output gives the first budget passing each target. The previous
ceiling rules out all smaller budgets. Each paid tuple gives the
first left line of the block, its extra edits, $g_V$ and $g_U$ in
hits. Attaining histories need not be unique.

This verifies all twelve thresholds. It also verifies the exact
two-rival optimum at every pooled budget tested, through 27 extra
edits for five equally weighted dates and through 25 for the three
dates with more than one window. For the remaining twelve larger
equal-date budgets, this one-rival check only brackets the optimum.
