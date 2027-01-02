# Can a timing shift of each whole series suffice?

Post hoc check for [T-3437](../../theories/current/clock-free-ray.md) · 26 December 2026

Performed by: @weals-theater · OpenAI Codex

[@antonakulov](https://github.com/DenisSergeevitch/whales2human/pull/3437#issuecomment-8102150637)
reported that a separate shift per series on each tag can preserve every
internal interval. We knew the proposed speeds. A new reader and a linear
program with rational checks reproduce all four on the same
[inputs and masks](README.md). This reuses 31 March 2015. File lines, click indices and exact
times agreed with [the earlier reader](marks.py) on both sides of
all 382 retained positions.

**Yes.** Allow ±1 ms per retained S19A row in its local clock. Move
every mark of that row together. With independent shifts across rows,
10 m/s is feasible in both excerpts with no omissions.

| Marks per tag | Free per mark, all | Rigid, all | Free per mark, ≤1 loss | Rigid, ≤1 loss |
| ---: | ---: | ---: | ---: | ---: |
| 156 | 0.077636 | 0.644733 | 0.019061 | 0.537061 |
| 226 | 6.569493 | 6.569493 | 4.080111 | 4.080111 |

These are minimum shared speed limits in m/s with free clock rate.
The first rigid omission removes click five of 2090/2375 (rank 28
on each side, ranks from zero). The second can remove click one of
2181/2468 or click three of 2180/2467 (ranks 117 or 118).
In the second excerpt the two exact squared bounds in
[rigid.txt](rigid.txt) equal those in [speed.txt](speed.txt). Any split
of 1 ms between a common shift and a residual per click gives the same
two optima there. The split admits every rigid shift by dividing it
proportionally and stays within the free per-click boxes.

## Which series need a larger allowance?

At the second excerpt's optima the shifts on 2180/2467 are +1/−1 ms
and on 2181/2468 are −1/+1 ms. The limiting increments between
those rows require opposite extremes to attain the bound. Two further
checks after seeing the fit distinguish what this means at 10 m/s
without omissions.

* **Widening just these four allowances suffices.** Keep ±0.5 ms
  on every other row. An exact fit exists with the B-to-A time
  multiplier 0.9968230153530987 chosen from an initial LP.
* **Moving only those four rows fails.** Fix all other rows at
  their published times. Ranks 35→36 and 31→32 from 2168/2455 and
  2169/2456 still require opposing ratios at least 121799/99539
  and 142139/118587. Their product forces at least 71.754168 m/s.

These are hypothetical tolerances. They do not calibrate the tags,
show an error on any particular row or establish a single direct
path. The original ±0.5 ms tests stand.

## Exact lower bound and witness

Use the [same direct-path geometry](envelope.md). All retained nominal
gaps on both tags exceed 2 ms. Thus shifts preserve strict order.
After sorting each side separately, an alignment is fixed by its
omissions. For successive ranks let the nominal increments in local
ms be x and y. Let u and w be the differences of their endpoint
shifts on A and B, bounded by r and s respectively. Each bound
is 0 within a row, 2 otherwise. For positive clock multiplier q put
P = Kq, Q = K/q and R = PQ = K². Here P and Q denote allowed ratios,
which may exceed the separate minima of the earlier box test. Require

$$
x+u \le P(y+w),\qquad y+w \le Q(x+u).
$$

Every edge requires P ≥ (x−r)/(y+s) and Q ≥ (y−s)/(x+r).
This screens all 24,336 and 51,076 omission pairs exactly by ranking
the fractions for each edge's three possible positions relative
to each tag's omission. As candidate ceilings use the attained values
at 28/28 and 117/117, located in an exploratory LP search. The other
survivors are 27/27 (excluded by the stronger bound below) and 118/118
(also attained). We also check the two uncut alignments.

**A stronger bound is needed when shifts are shared.** If two edges
i and j use the same ordered pair of row IDs on A and the same
ordered pair on B, their u and w coincide. Apply the first inequality
to j and the second to i. Cancel w, then use R ≥ 1 and u ≤ r to get

$$
x_j + r + P(y_i-y_j) \le R(x_i + r).
$$

For each ordering this gives an affine upper or lower bound on P
in terms of R, or a bound on R alone. Each lower line is nonincreasing
and each upper line strictly increasing. Requiring every lower line
to lie below every upper line gives a rational floor on R.
This is only a necessary test until we construct shifts.

For example, dropping 28/28 leaves two repeated row transitions.
In ranks after deletion, edges starting at 50 and 58 go from 2096 to
2097 and from 2381 to 2382. Edges starting at 72 and 70 go from
2100 to 2101 and from 2385 to 2386. The first pair caps P, the
second puts a floor under it. Together they require
R ≥ 452984068545/451688432332.

Choose P at the largest lower line at that floor, Q = R/P,
q = √(P/Q). The two displayed increment inequalities are now linear
in one local shift per row, with rational coefficients. SciPy proposes
a vertex. Equations with numerical residual within 1e−8 are candidates
for rational elimination. We check **all** bounds and corrected
increments as exact fractions. No tolerance enters acceptance.
Failure to recover a witness would leave a gap. Here all winning
bounds are attained. The speed in m/s is
$1500(\sqrt[4]{R}-1)/(\sqrt[4]{R}+1)$.

## Replay

Use Python 3.12.16, NumPy 2.3.5 and SciPy 1.17.0, with the two
[unchanged external inputs](README.md#inputs-and-credit). From the
repository root run

```bash
E=experiments/clock-free-ray
python3 -IB "$E/rigid.py" "$D" | diff -u "$E/rigid.txt" -
```

Expect no differences. Add `--details` after the directory and omit
the pipe to see the rational shift witnesses locally. Equivalent
vertices may differ across solvers. Keep detailed output private.
