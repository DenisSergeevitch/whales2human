## Why four mark pairs must be lost (post hoc)

The summary test extends to a loop of any number of receivers. Let row i
have room for nᵢ marks, with kᵢ one-to-one pairs leading to the next row.
Start a path at each mark of the largest row. At each step the paths still
alive reach distinct marks. At most nᵢ − kᵢ can end there. Thus at least

    max(0, max nᵢ − Σᵢ (nᵢ − kᵢ))

paths traverse the entire loop. Such a path must return to the mark it
started from if each receiver contributes at most one mark of that click.
The actual differences on the path then sum to zero. With each difference
within εᵢ of a signed printed lag, a residual above Σᵢ εᵢ in absolute value
is impossible when this count is positive. Allowing a larger row capacity
than the real number of marks is conservative. For three rows the bound
equals the largest cyclic bound in the plan. A zero bound proves nothing.

For the failing S19A triple take A, B and C as rows 1332, 1458 and 1473.
Number marks from **one** here (the optional checker output starts at
zero). B and C each have 13 marks. Only equal indices can pair between
them inside the printed band. In that same band there are exactly five
possible pairs from A to each of B and C, even before enforcing the
span. The table gives receiver indices, with a dash for no pair.

| A index | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| B index | – | 7 | 8 | 9 | 10 | 11 | – |
| C index | 7 | 8 | – | – | 11 | 12 | 13 |

All subsets of those pairs on each side respect the 5 ms span, since
the full set does. Two paths through the resulting graph are too long.

* A1 → C7 → B7 → A2 → C8 → B8 → A3 has six edges.
* C10 → B10 → A5 → C11 → B11 → A6 → C12 → B12 has seven.

Any three consecutive edges repeat a receiver. Every shorter stretch
uses each receiver at most once. To leave stretches no longer than two
edges, both paths need at least two cuts. All other components in this
triple fit as they are. With two cuts, the three remaining lengths are
between zero and two inclusive, summing to four on the first path and
five on the second. There are six and three such ordered triples,
respectively. So **four cuts suffice and 6 × 3 = 18 assignments** do
it. These are cuts of matched **pairs**, with no requirement that a
surviving link still meet the original catalogue threshold. No raw
mark is removed from the source.

The neighbouring A row 1331 uses only the first five B and C marks and
has one joint full assignment there. It cannot affect these two paths.
For the same sound in the timed S01 table (1346, 1476, 1497), subtract
six from every B and C index in the two paths. The same proof applies.
This is one case across two exports. The B alternative in the clock gate
has exactly the C indices above, so the conflict can disappear while all
three counts stay fixed.
