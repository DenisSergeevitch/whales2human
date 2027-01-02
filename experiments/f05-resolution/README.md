# F05 · How much could perfect alignment show?

The two recorded movements both came on March 2, the day with only one
fast opening. Even if that opening had coincided with a movement, **2 of
13** circular shifts would do at least as well. In fact neither movement
followed it, so **13 of 13** do at least as well. Omitting March 2 leaves
zero movements in 24 windows and a tail of one. Omitting any other day
leaves both fractions unchanged.

This is an exploratory [design calculation](plan.md) for
[T01](../../theories/current/dive-intention.md), using the
[original F05 table](../../theories/failed/fast-listener.md) by @vezmenov.
It asks how often a shifted fast label matches at least as many movements.
It does not refit F05's forecasts or revise the posture correction.
[Sharma et al.](../../SOURCES.md#s01-dominica-dialogues) supplied call
annotations and [Jacobs et al.](../../SOURCES.md#s06-depth-and-posture)
supplied depth and posture. Only the published counts were checked.

## What if movements were spread across dates?

Hold the window and fast counts fixed. In this hypothetical exercise
every movement follows a fast opening. Require a tail at most 1/20
even after dropping any one date. **Four movements are the minimum**
under both controls. How they are distributed matters.

Each string gives movements on March 2, 19, 26 and 31 respectively.
Fractions are the largest tails across the full set and each deletion.
These are all minimum allocations that pass.

| Control | Allocation (largest tail) |
| --- | --- |
| Circular shifts, most favorable fast order | 1012 (1/42), 1102 (1/60), 1111 (1/42), 1120 (1/35) |
| Circular shifts, least favorable fast order | 1111 (1/42), 1120 (1/35) |
| Shuffle within date, ignoring order | 1012 (10/231), 1021 (5/156), 1102 (1/33), 1111 (1/42), 1120 (1/65) |

For example, with one on each day, losing March 2 gives the largest
tail, (1/5)(2/7)(5/12) = 1/42. With just one on each of the first
three dates, losing March 2 gives 2/35, above 1/20.

Order matters most on March 31. With five fast labels in twelve windows,
the best pair of fast positions can recur in one to four shifts depending
on spacing. Five consecutive fast labels allow a unique end-to-end pair.
Fast labels at positions 1, 3, 5, 7 and 9 of 12 give four matches for every pair. A shuffle gives
5/33 regardless. These bounds optimize placement separately for each
order. They are neither estimated probabilities of a whale responding
nor a sample-size recommendation. Real windows may differ in activity
even within a day. Uniform phase is an assumption.

## Reproduce

From the repository root with Python 3.10+ and the F05 page at the
[planned blob](plan.md), run

```sh
python3 -I experiments/f05-resolution/audit.py
python3 -I experiments/f05-resolution/check.py
```

The first reads the four rows and enumerates shifts. The second uses
the printed sizes and counts subsets with equivalent circular gaps,
including rotational symmetry. Each date allows zero through its fast
count (1, 1, 2 and 5), giving 2 × 2 × 3 × 6 = **72 possible allocations**.
Both methods find the same four, two and five winning allocations above.
No simulation error applies. No raw tags, individual identities or hearing verified.

For a new paired study, inspect the distribution of opportunities across
dates and simulate the full history comparison with clustered departures
before reserving recordings. Verify both animals' prior turns and cue
arrival independently. A count match alone cannot separate a response
from shared activity.
