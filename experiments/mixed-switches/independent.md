# Independent mixed-boundary check

Performed by: @weals-theater with OpenAI Codex.

A separate calculation from the [plan](plan.md), using the pinned
[S19A file and encounter rule](plan.md#fixed-panel-and-error-units).
See [Assayag, Gero, Paradise and Diamant](../../SOURCES.md#s19a-retagged-deployment)
for source credits and terms. From the repository root set `csv` to
the path of the original CSV. Tested with Python 3.12.14 and NumPy 2.3.5.

```sh
python3 -I experiments/mixed-switches/independent.py "$csv" tools/encounters.csv
```

[The script](independent.py) prints the minimum M at each E, from
zero upward, and compact audit totals. It rebuilds the blocks. No
individual assignments or date results leave the calculation.

Within each block, keep separate counts of flipped zeros and flipped
ones and a flag indicating whether the last bit was flipped. Relative
to the observed change count, an edge adds zero if the two flip flags
agree. Otherwise add +1 for an originally constant edge and −1 for
an originally changing edge. Keep the smallest edge cost. A deletion
cannot improve the minimum because a restored bit can copy a neighbor,
increasing the subtracted count term weakly without adding a switch.
An empty word can be restored as a constant.

For a mixed corrected word, add copies next to existing bits so the
two totals are as balanced as possible. For a constant word compare
staying constant with introducing the other role at one end at a
cost of one change. Maximize the negative score across blocks by
combining only allocations undominated at lower or equal costs. Round
each block's gain down to multiples of 10⁻¹². With B blocks the true
minimum lies above the reported upper endpoint minus B × 10⁻¹².
The script requires a resolved sign throughout the rectangle between
the pure-error endpoints.

For j ≥ k ≥ 1 and f(i) = 1−y+y q^i,

    f(j+1) f(k−1) − f(j) f(k) = y (1−y) (1−q) (q^{k−1}−q^j) ≥ 0.

Concentrating omissions up to the cap gives an upper bound even
when the allocation that minimizes the score uses different slots.
The audit scans x upward one grid step at a time. At each x, the
smallest feasible y cannot increase. Test it and its predecessor
with integers using the concentrated omission bound. The printed
x and y are thousandths. Both risk columns evaluate the **mixed**
upper bound, even for designs chosen using only endpoints. They
bound the risk without estimating actual error probabilities.

The full and reduced endpoints are (104,211) and (60,120).
The first M at E = 28 on the full sample is 135. At E = 16 after
omitting the largest date it is 77. With q = 1/4 and cap one,
the full sample design uses (32,21), expected cost 157.705.
The endpoint-only design uses (29,19) with mixed bound 0.0662981.
Without a cap both use (29,951). At y = .950 even infinitely
precise arithmetic leaves a positive term .950 q^211 above .05.
