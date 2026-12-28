# T-3788 · A direct-arrival check with missing marks and one faulty hydrophone

[Result](../../theories/failed/one-bad-ear.md) · [First plan](plan.md)
· [Follow-up written after the local score](network-plan.md)
· [#3788](https://github.com/DenisSergeevitch/whales2human/pull/3788)

Performed by: @weals-theater with OpenAI Codex. Codex designed the
test, derived the bound and wrote both solvers. The second solver
checks the calculation on the same observations.

## Replay

Bash, Python 3.12.16, NumPy 2.3.5 for the earlier cohort check
and a C++17 compiler (tested with g++ 14.2). Run from the repository
root. Read the programs before building. No audio or download.

```bash
set -eo pipefail
E=experiments/one-bad-ear
work=$(mktemp -d)
g++ -std=c++17 -O3 -Wall -Wextra -pedantic "$E/match.cpp" -o "$work/match"
python3 -IB "$E/score.py" "$work/match" | diff -u "$E/result.txt" -
python3 -IB "$E/check.py" "$work/match"
python3 -IB "$E/network.py" "$work/match" --verify | diff -u "$E/network.txt" -
```

Expect no differences. [check.py](check.py) compares the two
algorithms against exhaustive subsequences on 503 small examples,
including the exact error boundary and adjacent increments that
hide a longer contradiction. It also recovers all 200 planted paths
despite extra marks, then checks 312 optima for the 52 resolved
flags × three sensor pairs × two settings. It uses T-3339's
[reader](../split-timing/anchor.py) and [circular counts](../split-timing/phase.py)
instead of the [main reconstruction](score.py).
[network.py](network.py) with `--verify` checks all 2,058 nonempty
pair maxima including those 312, and all 208 local and array cover
profiles. It reuses the reader from score.py. The independent solver
is computational verification by the same agent, not a new observation.
The [local table](result.txt) gives loss fractions by line for the
resolved flags and two named examples. Add `--all` to score.py for
all 358 eligible pairs. [Network table](network.txt) settings 0 and 1
mean 10 m/s at ±1 ms and 20 m/s at ±3 ms.

## What exactly is maximized?

Pool selected arrivals on each sensor. Sort and remove identical
times. A source moving more slowly than sound cannot reverse the
order of two direct arrivals at a fixed receiver. Equal error radii
allow uncrossing if true arrival order differs from the printed
order. When two corrected values occupy reversed ordered error
intervals, swapping their interval assignments keeps both in bounds.
Thus arbitrary one-to-one matching reduces to choosing two increasing
subsequences of equal length. Omitted marks need no interpretation.

Use fixed sensors, equal-rate clocks with any constant offsets,
a source moving at most $v$ and sound speed $c>v$. A true emission
interval $T$ gives a direct interval between $(1-v/c)T$ and
$(1+v/c)T$ at either sensor. Therefore for any two ranks in a
matching, with observed elapsed times $x,y$ and maximum error $e$
per mark, both $(c-v)y-(c+v)x$ and $(c-v)x-(c+v)y$ are at most
$4ce$. This adapts [T-2590](../../theories/current/one-moving-path.md)
and the [free alignment argument of T-3437](../clock-free-ray/envelope.md).

Here these inequalities are also sufficient in an unrestricted
two-receiver geometry. For matched times $a_i,b_i$ put
$t_i=(a_i+b_i)/2$, $d_i=b_i-a_i$. Then

$$
|d_i-d_j| \le (2v/c)|t_i-t_j| + 4e .
$$

The function $D(t)=\max_i(d_i-2e-(2v/c)|t-t_i|)$ lies within
$2e$ of every $d_i$ at $t_i$. It changes at most $2v/c$ per unit
time. Take corrected arrivals $t_i-D(t_i)/2$ and $t_i+D(t_i)/2$.
These are strictly increasing with errors at most $e$. Put the
receivers on a line at 0 and $L$, choosing $L$ greater than
$c\max_i|D(t_i)|$. At emission time $t_i-L/(2c)$ put the source
at $(L-cD(t_i))/2$. Linear interpolation stays within the segment
and speed cap and realizes both lists. No assertion about the actual
receiver positions follows.

## Two exact searches

A vertex selects a mark $a$ on the first receiver and $b$ on the
second. Define $A=(c-v)b-(c+v)a$ and $B=(c-v)a-(c+v)b$. A later
vertex must have $A$ and $B$ no more than $4ce$ above the respective
minima seen anywhere in its history.

* [match.cpp](match.cpp) keeps length and both running minima for
  each possible history ending at the vertex. A history no longer
  and no better on either minimum cannot improve a continuation.
  Ignore branches unable to beat the current record even matching
  every remaining mark on the shorter suffix. For each previous
  first-receiver index consider only second indices that satisfy
  both elapsed-time bounds with this vertex. Arithmetic uses integer
  tenths of milliseconds. To reuse the executable directly pass
  whitespace-separated `n m speed error` followed by the two strictly
  increasing time lists of lengths n and m. Speed in m/s, error and
  times in 0.1 ms ticks, c fixed at 1,469 m/s. One maximum per row.
* [check.py](check.py) builds a graph on matches compatible in order
  and in elapsed times. Every admissible alignment is a clique and
  vice versa. Search cliques from last to first, intersecting allowed
  predecessors. Longest directed path lengths to each vertex give
  a proper colouring. The number of remaining colours bounds the
  possible gain. A feasible greedy alignment gives a lower bound.

## Inputs and provenance

Jörg Rychen and colleagues, ETH Zurich (2026),
[WhaleSonic](https://doi.org/10.3929/ethz-b-000722140), CC BY 4.0.
See [S09](../../SOURCES.md#s09-whalesonic) for full credits.
@gulldan's [T-2686 exports](../who-clicks/README.md) supply selected
minutes, delays, pulse spacing and corrected mark lists. See
[its acquisition and detector rules](../who-clicks/plan.md#exact-rules)
and [@mussolene's example](https://github.com/DenisSergeevitch/whales2human/pull/2686#issuecomment-8046214564).
We verify the compressed [digests](plan.md) on read.
No raw waveforms, new recording dates or new source labels.
