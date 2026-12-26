# Second enumeration of the clock and speed limits

[Plan](plan.md) · [Envelope](envelope.md) · [Code](audit.py) · [Output](audit.txt)

With `D` pointing to the folder containing the two pinned CSVs, run
from the experiment directory with Python 3.12 and assertions enabled.

```bash
python3 -IB audit.py "$D" | diff -u audit.txt -
```

The script uses only the standard library. It parses the printed times
into integer ticks of 10⁻¹⁶ s and checks the deployment mask in neighboring
millisecond bins. All surviving times on each tag differ by more than
2 ms. The disjoint boxes guarantee strict order in these field cases.

## Branch on retained ranks

For $k$ omissions from two lists of $n$ marks, the match at retained
rank $r$ has original indices $(r+i_r,r+j_r)$, starting at zero.
Both offset sequences are nondecreasing integers in $[0,k]$.
Every such choice gives one alignment.

Visit ranks near large relative distortions of adjacent gaps first.
At each rank, try every offset pair between its already assigned
neighbors. Count each pair tried as one branch. Update both ratio
bounds against **every** assigned rank. Adding matches can only
increase the required $K^2$. Prune when it exceeds the ceiling or
the best complete score so far. At fixed speed stop at the first
witness. For a sharp minimum keep all ties. No state merging.

## Verify contacts at the limiting speed

Use local B time as the vertical coordinate. Its allowed slopes are
$L=1/(Kq)$ and $H=K/q$, where $q$ converts B time to A time.
With a free clock take $q=P/K$. Then $L=1/P$ and $H=K^2/P$ are
rational even when $K$ is irrational. With fixed rate use $1/K,K$.

Through every upper left corner draw a broken line with slopes
$L$ on the left and $H$ on the right. Take the pointwise minimum.
For each box use the earlier of its right edge and the point at
which this graph reaches its top. Check both coordinates of every
contact, strict order and both slope bounds directly with integers.
This verifies attainability under the [unbounded range
construction](envelope.md#a-construction-with-no-range-cap).

## Reading the output

The sharp rows give exact $K^2$ and speed in m/s for zero and at
most one loss. All optimal omission choices are shown as two tuples
of original indices. Fixed-speed rows give one witness and branch
counts by budget starting at zero. Witnesses can differ across solvers.

For each dropped series the last column gives the minimum at 10 m/s
with 0.5 ms radius and free clock, stopping after one loss.
The exact speed thresholds in these rows are an additional diagnostic
after scoring. The recordings and original selection remain the same.
