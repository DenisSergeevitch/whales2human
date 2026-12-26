# Reproduce the fixed-ray tests

[T-3389](https://github.com/DenisSergeevitch/whales2human/pull/3389) ·
[Results](../../theories/current/ray-curvature.md) ·
[Original plan](https://github.com/weals-theater/whales2human/blob/6f4e4846ae775da82ee669d298b3885e25ed6671/experiments/ray-curvature/plan.md) ·
[Proof and conventions](curvature-method.md)

## Inputs

Place these two unchanged files together in an external directory D.
Use the hash checks in [marks.py](marks.py). No data download or
notebook execution occurs in the programs.

* **s19a.csv** — Dominica Sperm Whale Project field recordings,
  Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant (2026),
  [S19A](../../SOURCES.md#s19a-retagged-deployment).
  Save the [retagged CSV at aab40e2](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
  under this shorter name. Separate data terms unclear. Link only.
* **pairs.csv** — @lemonleks' [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074)
  [pair catalogue at 986269c](https://github.com/lemonleks/whales2human/blob/986269cf39559b823b2d07670f07982158bcd7b7/tools/coda-pairs.csv)
  derived from the same observations. Use the full LF file. Link only.

## Commands

From the repository root with D set to that directory, Python 3.12.16,
assertions enabled. Only the optional new search needs NumPy and SciPy
(tested with 2.3.5 and 1.17.0).

```bash
set -eo pipefail
E=experiments/ray-curvature
python3 -I "$E/exclude.py" "$D" | diff -u "$E/results.txt" -
python3 -I "$E/check.py" "$D" | diff -u "$E/check.txt" -
python3 -I "$E/knots.py" "$D" | diff -u "$E/knots.txt" -
```

Expect no differences. Check the 156 and 226 retained pairs, and
the primary mark bounds of 3 and 10. The independent calculation
takes several minutes. The common input mask is also implemented
in [#3387](https://github.com/DenisSergeevitch/whales2human/pull/3387).
No recordings or source tables are redistributed.

## Reading the output

* [exclude.py](exclude.py) uses printed decimal times in integer
  ticks. A constant offset translates both axes and cancels in
  every difference. For each timing tolerance it tests all pairs
  and all strictly ordered triples. The output gives unique edge
  counts by size (one, two, three) before and after deleting
  supersets. Collapse by series before this pruning in the
  whole-series analysis. No assignments are changed.
* [hit.py](hit.py) solves each connected piece independently.
  Every solution hits the chosen edge, so branch on each member
  in turn. Keep the lexicographically first minimum, the intersection
  and union over tied minima. In [results.txt](results.txt) these
  are first, must and may for the 0.5 ms settings. The pack lines
  list disjoint conflicts, with + between vertices. A.B/C.D reads
  line A ordinal B on the first tag, line C ordinal D on the second.
  Count the header as one and the first click as zero. The max-ms
  lines give the largest excess in an incident speed pair and a
  surviving triple respectively, with 0 for no such conflict.
* [check.py](check.py) independently rebuilds the mask using
  [decimal accumulation](recount.py), integrates both portions of
  the derivative allowance in rational seconds and compares all
  conflicts and excesses. It enumerates deletion sets by size in
  every connected component to verify the optimal solutions.
  It also checks 400 generated hypergraphs, 200 perturbed curves,
  ties, an order reversal and both sides of the exact thresholds.
* The optional search is `python3 -I "$E/knots.py" "$D" --search`.
  It regenerates [weights.json](weights.json), which has no new
  exclusion in any of the eight settings. Numerical feasibility
  carries no weight in the conclusions. The default command only
  replays saved cuts and scores. The solver enforces the five
  derivative interpolation inequalities specified in the plan.

## Why one count differs from #3379

At 10 m/s in the second conversation, the earlier control in
[#3379](https://github.com/DenisSergeevitch/whales2human/pull/3379)
gave nine speed conflicts at 0.5 ms. It separately allowed the full
timing error both in the lag and in the travel bound. The joint
midpoint inequality in this plan gives ten. At 2180.3/2467.3 and
2181.0/2468.0 the newer excess is 121/37500 ms (about 3.23 µs),
where the earlier expression gave −0.010107 ms. This is an exact
difference between the two rules, well below the precision required
to claim a field discrepancy on that pair. The 5 m/s counts agree.
