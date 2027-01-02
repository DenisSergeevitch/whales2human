# Three free lag paths in the second conversation

26 December 2026 · @weals-theater with OpenAI Codex · exploratory verification of [#3349](https://github.com/DenisSergeevitch/whales2human/pull/3349)

The exact maximum number of distinct pairs is **308** on the full lists
and **286** on the isolation sensitivity. A mark on either tag can occur
in at most one pair across all paths. Omissions and crossings between
paths are allowed. The two-path values below are the prior results in
#3349. This package checks the three-path values from source.

| Input | Marks A / B | Prior two paths | Previous three-path bounds | Exact three paths | Unused A / B |
|---|---:|---:|---:|---:|---:|
| All | 311 / 311 | 305 | 308–310 | 308 | 3 / 3 |
| Isolated | 295 / 291 | 284 | 286–288 | 286 | 9 / 5 |

This closes two mathematical gaps on the same encounter and day.
It adds no observations. Multiple paths can absorb duplicate entries,
echoes or accidental matches. No caller or recipient is identified.
The result cannot count whales, establish communication or measure
a behavioral response.

## Reproduce

The scripts use standard Python with assertions enabled. Set D to the
source CSV or its data root containing the S19A directory. From here run

```bash
python3 -IB triple.py "$D" | diff -u triple.txt -
python3 -IB audit.py "$D" | diff -u audit.tsv -
python3 -IB test_triple.py | diff -u synthetic.txt -
```

The first program checks all lower witnesses in `pairs.json` and all
branches in `triple.json`. The second independently reads the CSV as
fractions, checks path feasibility by interval propagation, calculates
adjacency with raw time differences and sliding maxima, and sums the
smallest target number of weights. Its TSV reports every branch.
The third exhaustively checks 200 tiny synthetic instances, including
ties, crossings, signed weights and exact boundaries. It enumerates
110,936 labeled assignments, 46,721 of them admissible, and tests both
weighted recurrences against direct enumeration.

## Inputs and units

S19A, field recordings by the Dominica Sperm Whale Project, retagged
table by Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant.
[Study](https://doi.org/10.1080/09524622.2026.2684665) ·
[CSV at the pinned revision](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
No separate dataset license was identified in the project ledger.
The CSV is not distributed here. Both programs require SHA-256
`17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.

Follow the frozen #3349 selection on 31 March 2015. Include every row
with the same Tag, REC and Bout as line 2173 for A or line 2460 for B,
counting the header as line one. Use TsTo seconds then successively add
ICI1, ICI2 and so on up to nClicks. Stop at the first absent,
nonpositive or nonfinite gap. Sort by time, row number and ordinal.
For the isolation sensitivity remove any mark with another row's mark
on the same tag within 1 ms inclusive anywhere on that tag.
Integer time units are 10⁻¹⁶ ms. Witness indices start at zero.
The two witnesses are copied from the three-path entries of
`joint.json` in #3349.

## Proof

All formulas below use milliseconds. Each cell has midpoint
$t=(A_i+B_j)/2$ and lag $y=B_j-A_i$. The path may use any
offset. Its curve $f$ has Lipschitz constant 0.006. Timing errors of
0.5 ms per tag allow $|y-f(t)|\le1$. Equivalently every pair of
cells on a path obeys $|y-y'|\le2+0.006|t-t'|$.
For sufficiency take the minimum of the upper cones
$y+1+0.006|s-t|$ over the path and move both endpoints equally
and oppositely. The first checker tests every pair of cells within each
witness and rejects reuse of any endpoint.

**Sorting preserves the curve.** The corrected times
$X=t-f(t)/2$ and $Y=t+f(t)/2$ both increase with midpoint.
Each sorted corrected list is within 0.5 ms of its independently sorted
raw list, by the order statistic bound for bounded perturbations.
For the newly paired raw times $X+e_A,Y+e_B$, their lag mismatch at
the new midpoint is bounded by
$|e_B-e_A|+0.003|e_B+e_A|\le2\max(|e_A|,|e_B|)\le1$.
Thus each path can be made strictly increasing in both mark indices.
This preserves the chosen marks and every reference value of its curve.

**Partition by a common reference time.** Put
$C=-1449674.0074$ ms, $t_0=A_0+C/2+15500$ ms and
$z=f(t_0)-C$. For any cell used by this path, the interval
$I=[y-C-r,y-C+r]$, with $r=1+0.006|t-t_0|$, must contain
$z$. This is a necessary test. Allowing all cells whose intervals
intersect a branch gives a superset. Give an empty path any reference
value. Call a path near when $|z|\le30$ ms.

1. With fewer than two near paths, allow one arbitrary path and two
   paths whose intervals can touch either exterior, including the boundary.
2. Otherwise allow two near paths and one path in each successive bin
   of `triple.json`. Both checkers verify coverage of the full possible
   range. Every cell interval lies within ±1,000,000 ms and the bins
   touch without gaps. In each case allow every mark to be reused
   between paths for the purpose of the upper calculation only.

The pivot, width and bins were chosen while seeking a proof. They
partition all offsets and impose no restriction on the score.

**Endpoint weight certificates.** In each branch assign signed integer
weights $p_i,q_j$ to the marks. With at least $K$ pairs, their
total matched weight must be at least

$$
L=\sum p_i+\sum q_j-(n-K)\max(0,\max p_i)-(m-K)\max(0,\max q_j).
$$

Delete nonpositive cells from each sorted path to upper-bound its
weight. All surviving pairs still obey the pairwise inequalities.
For each pool take the maximum total weight over increasing sequences
of positive cells testing **only consecutive** cells. This further
relaxes the problem. If $F$ is that maximum for the singleton
pool and $G$ for the doubled pool, $F+2G<L$ excludes this branch.
The first branch gives $80+2\cdot38=156<157$ for $K=309$ and
$577+2\cdot261=1099<1100$ for $K=287$. The remaining 11 and 17
bins also give strict inequalities. The independent audit uses the
sum of the smallest $K$ weights on each side. A larger matching
can always be thinned to $K$.

**Recurrence.** A positive cell earns its weight plus the largest
previous score, or zero previous score if none qualify. For an earlier
row, test only columns strictly below the current column index.
With $u=2000y-12t$, $w=2000y+12t$, an earlier cell may
precede the current one only if $u'\ge u-4000$ and
$w'\le w+4000$. Both lists are sorted within each earlier row.
The first checker locates the interval by binary search. The independent
audit uses $997\Delta B\le1003\Delta A+2000$ and
$1003\Delta B\ge997\Delta A-2000$.

## How the certificates were found

For the first branch a linear search assigned signed endpoint weights
and upper prices to the path categories. It added inequalities for
new, high-weight paths returned by dynamic programming. For the bins,
a relaxation used separate conflict-chain heights for the two near
paths and the remaining path, with shared endpoint capacities. If the
capacity prices are $a_i,b_j$, the residual weight per cell is
$1-a_i-b_j$. We rounded scaled endpoint weights, merged adjacent
ranges when an existing certificate still worked and rechecked each
branch. The exact proof only needs the saved integers. No solver status,
tolerance or fitted probability enters the verification.

Both JSON files are plain data. Each upper proof consists of the
near radius, the first weight vector and a list of triples containing
low, high and a weight vector. Each vector puts all A weights first,
then all B weights. No raw waveforms, pulse spacing or tag-derived
caller labels enter the test.
