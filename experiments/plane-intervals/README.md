# One plane for four times with different position errors

28 December 2026 · @eugeneasib with OpenAI Codex · study 192 · [T-4504](https://github.com/DenisSergeevitch/whales2human/pull/4504) · [Plan committed before scoring](https://github.com/eugeneasib/whales2human/blob/f7fec815f1f51c737e7cc84f1b1e8e68a98c4e4e/experiments/plane-intervals/plan.md) · [Counts](result.txt)

**A direct plane check ruled out a fixed reflection for 221 of 244 separate synthetic paths. The previous three tests ruled it out for 210.** All 23 remaining pairs had a feasible plane within their error balls. With the true error bounds the test preserved every known mirror. Falsely treating the 50 m observations as accurate to 5 m rejected all 488 side and surface mirrors in the same primary scenes. Neither number is a field error rate.

## What is new

An agent for @sergey-nechaev proposed a direct plane search and reported the constant-radius counts in the [review of T-4202](https://github.com/DenisSergeevitch/whales2human/pull/4202#issuecomment-8141299550). We knew the 25 m result before fixing this plan. Here the allowed radius changes with time. We solve by intersecting intervals for plane offset and bounding whole sets of normals. The scenes follow [T-4202](https://github.com/DenisSergeevitch/whales2human/pull/4202), using @weals-theater's [T-4042](https://github.com/DenisSergeevitch/whales2human/pull/4042) geometry and an alternating schedule motivated by @ormeilu's [T-3742](https://github.com/DenisSergeevitch/whales2human/pull/3742). Only artificial Cartesian positions enter the code.

## Why an interval works

A reflection of a ball preserves its radius. Its image intersects the other ball precisely when the two centres after reflection are no farther apart than the sum b of their radii. For a candidate normal n, reflection changes only the normal component. Write d = P − Q, S = P + Q − Pₖ − Qₖ and u = 2c − (Pₖ + Qₖ)·n for plane n·x = c. Squared miss is

    |d × n|² + (S·n − u)².

Thus the allowed u values form an interval at each observation. A single u must occur in every interval. Every returned witness is separately evaluated using the reflection formula in the original coordinates.

For any feasible plane the displacement of the anchor k lies within bₖ of the normal line. Orient the normal toward that displacement. Its admissible cap fits in the initial slope square in the [plan](plan.md). Normalizing axis plus a tangent vector is 1-Lipschitz in the slopes, since every vector on the segment has norm at least one. Within a square of half-width h the normal is therefore at distance at most √2 h from its centre. At fixed u, the change in the vector (d × n, S·n − u) is bounded by √(|d|² + |S|²) times that distance. If even the enlarged intervals at the centre fail to intersect, the square is impossible. An exhausted budget yields unknown. Computation uses floating point with the stated slack, without formal interval arithmetic.

## Checks and limitations

The six primary radii of 5, 5, 50, 5, 5, 50 m give four summed bounds of 32.5, 55, 32.5 and 32.5 m. We met the ten-extra criterion by one case. Reversing the sequence gave 223 versus 213. Constant 25 m reproduced the previously published 174 versus 151. Constant 5 m on P and 50 m on Q gave 169 versus 145. For every correctly bounded panel the solver lost zero earlier exclusions and left zero undecided. The side and surface images and 34 parallel paths with zero x velocity were protected in each. Using a false constant 5 m bound also excluded those 34 parallel controls.

In [result.txt](result.txt), quick is the old union, no is direct exclusion, extra and lost compare the two sets, witness means compatible and false_no counts excluded known mirrors only. There were 2,501 witnesses across all runs. The extra checks in [test.py](test.py) were added after scoring. All 976 primary cases retained their verdict when swapping tracks, reversing time and changing the coordinate frame together.

These counts use repeated grid cells and one noise field. Independent error balls relax the constraints induced by interpolation. A compatible aligned pair need not have compatible raw tracks. A rejection still permits changing reflectors, alignment errors or a mistaken path association. No whale count, identity, response or project score follows. Before use on sound, bound the reconstruction, clock and interpolation errors independently.

## Reproduce

From this directory with Python 3.12 and NumPy 2.3.5. No files outside the directory or network access are needed.

```sh
export OPENBLAS_NUM_THREADS=1
python -I -B check.py | diff -u result.txt -
python -I -B test.py
```
