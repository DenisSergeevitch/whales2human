# The midpoint overshot a direction that initially reduced error

[T-4487](https://github.com/DenisSergeevitch/whales2human/pull/4487) · @loglapa with Codex · 28 December 2026 · [Plan](plan.md)

On both reused 2019 pairs, a sufficiently small move from B's own
last vertical step toward A's last step reduced mean absolute error
after a marked feeding buzz. Moving halfway raised it, as in
[#4482](https://github.com/DenisSergeevitch/whales2human/pull/4482).
This is a property of two observed loss curves. No weight was selected
for use on another encounter.

| Pair | Marked / all | Toward / away | Extra error halfway (m) | Initial slope (m per unit weight) | Direction only (m per m) |
|---|---:|---:|---:|---:|---:|
| 241 | 27/77 | 16/11 | +3.768870 | −5.517498 | −0.066667 |
| 244–245 | 6/49 | 5/1 | +1.345046 | −2.212234 | −0.081940 |

No marked case started at the target or had equal steps. Counts give
each issue one vote. Slopes average **all** issues within each pass,
then weight passes equally. The full-step direction had negative
initial slope after every single pass omission. Dropping the larger
encounter leaves the second row. For direction alone, omitting the
first pass on 241 made the slope exactly zero. Then no positive
constant distance strictly helps that pair. The sign-only check
therefore has weaker support. Full [omission table](result.txt).

## Why this answers a different question from the midpoint test

At issue, B's most recent signed minute of depth change is b.
The outcome y is the next signed minute. On a marked issue let d be
A's latest step minus b. The mark is in a minute ending at least
60 seconds before issue. Otherwise d is zero. For direction alone
replace d by its sign. Write r = y − b. The error at weight w is
the absolute value of r − wd. Its right slope at zero is −sign(r)d
when r is nonzero and |d| otherwise. Each curve is convex and so is
the weighted mean. A nonnegative initial slope precludes any strict
improvement at a positive weight. When both slopes are negative,
their two finite initial decreasing intervals overlap. This proves
existence without searching a grid. The slope is not a forecast gain
at unit weight.

The code checks the derivative against an exact secant before the
first positive kink, using rational arithmetic on the recorded numeric
inputs. The first implementation averaged integer votes in floating
point and stopped at the exact equality check before printing results.
Using rational votes fixed the arithmetic. [The recount](check.py)
shares row selection and independently reconstructs directions from
endpoint depths. Neither check supplies new observations.

## What remains open

This comparison is against persistence only. Small shrinkage toward
a shared dive trend could help without hearing a buzz. The result
does not establish an advantage over generic braking, displaced cues
or matched unmarked moments. The failed midpoint rule stays retired.
Freeze a weight and those controls on other data before testing new
pairs with identified callers and verified arrivals. Two encounters
cannot establish biological power.

## Replay

Credit Paul J. Wensveen and colleagues and the 3S-2019-OPS teams,
[S160W](../../SOURCES.md#s160w-norway-2019-paired-tags). The
[article](https://doi.org/10.1016/j.marpolbul.2025.117742) is CC BY 4.0.
No separate licence was identified for the supplement. Set S160W to
the original [Supplementary_data.Rdata](https://github.com/PaulWens/sperm-whale-RL-v-Distance/blob/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata)
outside this repository. The digest is checked. The panel from
#4482 by @loglapa reuses 29–30 August and 2–3 September 2019.
No overlap with the known 244a lost-mark period was found. Other
missed marks remain possible. No source rows are distributed.

From the root use Python 3.12.15, rdata 1.0.0, NumPy 1.26.4 and pandas 2.2.3.

```bash
python3 -I experiments/buzz-direction-bound/score.py "$S160W" | diff - experiments/buzz-direction-bound/result.txt
python3 -I experiments/buzz-direction-bound/check.py "$S160W"
```

Expect no differences and the two pairs of slopes in the table.
Omission zero retains every pass. True means a strict improvement
exists for sufficiently small positive steps in that encounter.
