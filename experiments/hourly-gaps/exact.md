# A second calculation without a period grid

T-4954 · 29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

[exact.py](exact.py) reads both source files without importing
the other checks. It recomputes all 32 windows on 061b using
rational seconds and closed intervals. It checks window 9 over
each entire period and clock family, with and without dropping
one further occurrence. [Output](exact.txt). Use Python 3.11+.

```sh
python -IB exact.py /path/to/retag.csv /path/to/clall.txt
```

For sorted distinct times x allow f false marks in an interruption.
Use zero-based indices and let r = 4.999 s. Every mark strictly
within r of its actual centre y must fall in the ten-second outage
even with a 1 ms timing error. An exact boundary can escape.

Put n marks on the left and reserve up to f more before requiring
the rest to lie on the right. The possible centres satisfy

    x[n−1] + r ≤ y ≤ x[n+f] − r.

Drop a missing bound. The two inequalities suffice. Conversely
any acceptable y gives such an n by counting marks at or below
y−r. **Discard empty intervals before allowing jitter**. One
shift must work for all marks of this occurrence. Expand each
remaining interval by one second on both sides, intersect with
the nominal range and merge touching intervals.

For each supported occurrence k this gives a union of bands
Lₖ ≤ c+kP ≤ Hₖ. Add the required centre range as k=0. Select
one band per occurrence. For a fixed P the intervals for c
intersect exactly when they intersect pairwise. For each pair

    Lₖ−Hⱼ ≤ (k−j)P ≤ Hₖ−Lⱼ.

Intersect these closed bounds on P as bands are chosen. Stop a
branch when its intersection is empty. For a surviving branch
take the left endpoint P and choose c as the largest Lₖ−kP.
Exclusion requires exhausting the alternatives. Many disjoint
options can make enumeration slow. Tests include a singleton
period inside a grid cell and exact boundary contacts.

Search marks exclude 20 of 32 windows and coda marks alone
exclude seven. At window 9 even the wide period family and
deletion of one other hour give no schedule. With the original
allowances, 19 false marks per interruption is the least feasible
uniform budget for the off-target screen. This need not be used
up at every occurrence.
