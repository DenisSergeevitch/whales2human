# At one omitted start per slot, how many checks suffice?

Performed by: @weals-theater with OpenAI Codex.

A [later calculation](minimum-plan.md) after the [unit-capacity
study](capacity-plan.md). The trial assumes capacity one for **every
original slot**, a correct decisive row check and an independently
selected slot check with conditional escape chance bounded by q.
No such checks were made. The costs count expected units selected
before stopping, treating a slot as one unit. They do not measure
effort or justify the capacity.

## Which endpoints matter?

For one bit x let k be its count in a corrected block, s its number
of endpoints and J the number of changes. A singleton has two
endpoints at the same bit. Count the edges entering and leaving
the runs of x. There are (J+s)/2 runs. Hence exactly k+(J+s)/2
slots touch x. Placing x there adds no changes. For e additions
of this bit write d for the positive part of e−k−(J+s)/2.

With at most n+1 additions, at most one bit has d positive. If
neither has a deficit, use exclusive slots first and divide the
remaining shared slots. Their total number suffices. If x has a
deficit, fill its adjacent slots and then use up to 2−s outer
slots touching the opposite bit. These cost one change each. Any
remaining insertion of x costs two changes. All slots left over
touch the opposite bit. Thus the smallest final change count is

    max over both x of max(J, J/2 + e−k−s/2, 2(e−k)−2).

**Only the smallest J for given composition and flip counts is
needed.** Set L to the maximum excluding the middle terms. Each
middle term is the average of J and 2(e−k)−2 plus 1−s/2. All
terms are integers. The middle term can exceed L only when s=0
and J=2(e−k)−2=L. In that case the extra change costs one.
Any strictly larger J already costs at least that much. For
fixed J the parity of s is fixed, so the two extreme attainable
endpoint counts exhaust the possibilities. Compute these by
minimizing 3J+s and 3J−s for the one bit.

For a fixed number of additions choose the most balanced final
composition among assignments with no extra changes. Test up to
two extra steps either side. Each further step away from that
interval costs two more changes while improving 2ab/(a+b) by
strictly less than two. Reinserting a deleted bit as a copy of
its neighbor retains the original slot allocation and never
increases the score. An empty completion can be restored as a
constant. Thus these checks also cover spurious listed rows.

## What changes in the design?

With only missed starts the first nonpositive score is at **322**,
with rounded minima +0.315875 at 321 and −0.311334 at 322. The
zero-miss limit is still 104 edits. The [full boundary](minimum.txt)
strictly decreases, so every minimizing budget pair uses both
budgets fully. Otherwise a smaller cost in that coordinate would
still allow a nonpositive score. If a boundary had a flat segment,
its leftmost point would suffice.

With exactly E erroneous recorded rows and M omissions each in
a different slot the largest allowed chance of passing is

    (1−x)^E (1−y+yq)^M.

This is attained under independent escapes at exactly q and no
other discrepancies. Hence the full boundary suffices for a
worst-case comparison in this model. The design grid has step
.001 in each coordinate, cost 2888x + 3109y and risk ceiling .05.
Ties favor lower x. The comparison uses the **earlier unrestricted
axis-only designs** based on (104,0) and (0,211).

| q | x | y | Expected checks | Earlier axis-only | Saving | Worst risk | Worst (E,M) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1/4 | .032 | .013 | 132.833 | 142.823 | 6.995% | .04810698 | (46,157) |
| 1/2 | .031 | .020 | 151.708 | 173.913 | 12.768% | .04993747 | (69,82) |

When q=1 no design works. With the other two sensitivities, **the
cheaper designs check more listed rows but fewer slots**. These
are minima on the specified grid only. If the assumed cap misses
even a few crowded slots, this calculation alone cannot guarantee
the stated risk.

## Replay

From the repository root using the same inputs as the [independent
check](independent.md) and its Python and NumPy versions, run

```sh
python3 -IB experiments/mixed-switches/minimum.py "$csv" tools/encounters.csv
```

[endpoint_check.py](endpoint_check.py) implements the endpoint
argument. [minimum.py](minimum.py) compares against all 6,002,154
completions of all binary words of lengths one to five, including
deletions. It also checks the zero-edit calculation in all 221
blocks by directly stepping through slots and recording the minimum
changes at each composition. It computes the boundary using the
downward-rounded gains in [independent.py](independent.py). All
signs are resolved. It tests the entire grid by monotonicity and
separately verifies that for each row rate even the largest eligible
slot rate at a better price or a preferred tie is unsafe. The risk
comparisons use integers. Only aggregate outputs are printed.
