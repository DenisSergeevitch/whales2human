# Testing a repeating gap with an unknown phase

T-4954 · [Question and results](README.md) · [Primary plan](plan.md) ·
[Later checks](sensitivity-plan.md)

## Try another series

[scan.py](scan.py) accepts one decimal mark time per line, in seconds,
on one elapsed clock. The two positional numbers after the file name
are the ends of the queried interval. Use a dash for standard input.
The example makes one short gap in a dense synthetic list and asks
whether a gap like it could recur once per minute.

```sh
cd experiments/hourly-gaps
python3 -IB -c "for t in range(241): print(t) if abs(t-90)>=5 else None" |
  python3 -IB scan.py - 90 90 --period 60 --variation .1 --jitter .5 --guard 5
```

It prints `Main excluded` and `Lose-one excluded`. Keeping that gap
but repeating it every minute changes the answer.

```sh
python3 -IB -c "for t in range(241): print(t) if abs(t%60-30)>=5 else None" |
  python3 -IB scan.py - 90 90 --period 60 --variation .1 --jitter .5 --guard 5
```

Now both lines give examples. One simple solution has period exactly
60 seconds, a center at second 90 and no jitter. The program can
print another one. The first line lists the other cycles, here
−1, 1 and 2. Set `--false 0` to require a completely empty interval.

| Option | Meaning | Default in seconds unless stated |
| --- | --- | ---: |
| `--period` | Central period | 3600 |
| `--variation` | How far the fixed period can lie either side | 0.18 |
| `--step` | Width of each period cell | 0.01 |
| `--width` | Full interruption duration | 10 |
| `--jitter` | Maximum displacement separately on each cycle | 1 |
| `--error` | Absolute error per listed time and queried edge | 0.001 |
| `--offset` | Absolute difference between query and list clocks | 0 |
| `--guard` | Exclusion either side of the queried interval | 1800 |
| `--false` | Marks allowed inside each interruption | 1 mark |

For the [061b test](check.py) use an offset allowance of 5 s for
search clicks or zero for coda starts. The series must use a common
unit and origin up to this difference. If a recorder removes time
from its file when it stops listening, a schedule in real time need
not recur at the same period in the file.

The main result is exclusion, a feasible example, unresolved or
insufficient cycles. Lose-one also permits one whole repeat to
violate the rule. At least two complete other cycles are required.
An example lists the center relative to the query midpoint, period,
offset to **add to query times**, and individual cycle jitters in
seconds. `skip` spends the one-cycle allowance. `target_also`
indicates whether the same example can clear the marks inside the
guard too. Those marks never contribute to the primary rejection.
The commands run locally. The program sorts and deduplicates input.
Exact decimals are stored as integer ticks of 10⁻¹⁸ s to retain the
listed digits. This does not imply physical precision. The step
must divide twice the variation. Width and step must each be an even
number of ticks.

## Why an exclusion covers continuous time

Let P be one fixed but unknown period and c the nominal center of
an interruption numbered zero. Actual centers are c+kP+jₖ with
|jₖ| ≤ J. An interruption has half-width H. The mark tolerance is
e and the clock allowance is D. For contact with a closed query
[l,u] one needs c in

    [l−D−H−J−e, u+D+H+J+e] = [a,b].

This already includes the target jitter. **Each other** cycle gets
a separate jitter. Use the full period range [L,U] to retain only
cycles whose entire possible footprint

    [a+min(kL,kU)−J−H, b+max(kL,kU)+J+H]

is inside the first-to-last observed span inset by e and disjoint
from the closed guard around the query. Touching a support edge
is admissible. Touching the guard excludes that cycle. Spanning
a time in the table provides no evidence of recording coverage.

Take a closed period cell [p−s,p+s]. Any mark x with

    |x−c−kp| < r,    r = H−e−J−|k|s,

must fall strictly inside that occurrence. This follows by adding
the three possible errors. If r ≤ 0 this check imposes no restriction.
Allow m marks per interruption. For sorted times x, a group of
m+1 consecutive marks starting at i forbids the **open** range

    (x[i+m]−kp−r, x[i]−kp+r)

of c. Any group of too many interior marks contains a consecutive
one. Union these ranges within each cycle. Preserve a singleton
where two open ranges meet. For the period cell to be impossible,
the union over cycles must cover the entire closed [a,b].
If every cell is impossible, no period or phase works. A surviving
cell by itself is inconclusive. The program checks possible examples
using the cell center and both endpoints as trial periods.

For one missed repeat, let S and T be the current allowed phase
sets for zero and at most one miss, initially both [a,b]. If F
is the new cycle's allowed set, update simultaneously

    S′ = S ∩ F,    T′ = S ∪ (T ∩ F).

This counts contradictions in **different** cycles. Two forbidden
mark groups in the same cycle cannot spend the allowance twice.
For the wider period test, [sensitivity.py](sensitivity.py) checks
a group of adjacent cells as one larger cell whenever possible.
Only groups that fail to exclude need subdivision. The bound uses
the actual group half-width, including for odd numbers of cells.

## How to check a surviving phase

Fix P and first compute forbidden **actual** centers for each cycle,
with radius H−e. Merge overlapping open intervals. Only then shrink
each connected ban by J at each end. This leaves exactly the nominal
centers from which **no** permitted jitter can escape, since the
entire connected jitter interval must lie in a single connected
ban. Shrinking the original bans before merging need not be exact.
For example at nominal center zero, H=5, J=1 and zero spurious
marks, readings at −4.5 and 4.5 each escape for some jitter but
cannot both escape for one jitter.

Intersect the surviving sets for all cycles, allowing a missed
cycle if requested. Select a point inside a surviving component,
preferring a simple millisecond value when available. Verify the
actual jitter separately for each cycle and directly count strict
interior marks. For the stronger secondary impossibility test, use
the merged bans and shrink by J+|k|s. This allows each occurrence
to vary across the period cell separately. It can only enlarge the
feasible set. [verify.py](verify.py) checks the printed examples
by direct substitution and applies this stronger test to two
secondary cases left unresolved by the primary method.

## Independent test without period cells

[A second calculation](exact.md) works with intervals of permitted
centers in each cycle, chooses one per cycle and eliminates the
common center from all of their inequalities. It uses rational
arithmetic and directly tests every period in the range.
