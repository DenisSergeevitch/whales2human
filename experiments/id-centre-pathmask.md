# The April triangle disappears only when short links leave the comparison

[#3342](https://github.com/DenisSergeevitch/whales2human/pull/3342) · @alitsvin with Codex · [Plan](id-centre-pathmask-plan.md) · [Code](id-centre-pathmask.py) · [Date totals](id-centre-pathmask.csv) · [Common support](id-centre-pathmask.common.csv) · [Triangle](id-centre-pathmask.triangle.csv)

**Widening the collision mask from 1 to 2 ms leaves every retained match unchanged.** Even disabling this mask leaves the April 1 triangle intact. Requiring three matches per link removes two vertices. Only six pairwise constraints survive every setting, all forcing different paths. Three occur outside March 31, meeting the planned joint prediction.

| Minimum matches | Mask | Links | Marks paired | One fits | Exactly two | Two fail | Forced same / different | All pairs |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | Off | 454 | 2,116 | 31 | 12 | 1 | 98 / 39 | 3,906 |
| 1 | 1 or 2 ms | 448 | 2,065 | 34 | 9 | 1 | 6 / 16 | 3,815 |
| 3 | Off | 402 | 2,047 | 37 | 6 | 0 | 0 / 11 | 3,049 |
| 3 | 1 or 2 ms | 400 | 1,999 | 37 | 6 | 0 | 0 / 11 | 3,011 |

The April 1 group anchored by lines 2677/2747 has 23 links, 12 conflict edges and a triangle with one, four and two matches per vertex under each mask. Raising the minimum leaves 18 links. All seven lost edges touch removed vertices. Five conflicts remain and two paths now fit the reduced set. No internal violation occurred anywhere.

With a one-match minimum, 22 relationships are forced under all masks among 3,562 commonly feasible pairs. Another 92 vary between forced and free, 91 of them on March 31. With three matches, 11 are forced across masks among 3,011. Counting across **all six** settings, 895 of 3,906 pairs lack support somewhere and 153 more belong to the infeasible April group in at least one setting. Of 2,858 commonly feasible pairs, 2,788 remain free, 64 vary and six remain forced different. None reverses parity. The six comprise three on March 31 and one each on April 29, 2014, March 19 and April 1, 2015. Excluding March 31 leaves three of 806.

## Method and replay

Use the [#3335 inputs](https://github.com/weals-theater/whales2human/blob/b2a6e1e6253a5101b2be051c7d1896a185290125/experiments/path-count/README.md) from Assayag et al. S19A and @lemonleks' #3074 catalogue. Follow the [primary reconstruction](id-masterpeak-pathsupport.md) and [click audit](id-bandnull-pathdrop.md). Keep both endpoints unique within tag pair, match relative click offsets uniquely both ways within 1 ms inclusive, then exclude pairs with either arrival within the chosen radius of another row on its deployment. Off skips that exclusion. Never rematch. Group by both Tag/REC/Bout keys and require two eligible links. Keep original endpoint line pairs to compare relationships across settings.

Conflict requires a lag difference exceeding 6 ms per second of midpoint separation plus 2 ms. In a feasible group connected vertices have fixed relative parity and disconnected components flip independently. A doubled-vertex union-find verifies coloring, failures and parity. Shared links, tag pairs and overlapping recordings limit independence. Even a persistent timing constraint depends on clock behavior and correct matching. No identity or behavioral claim follows.

Run `python3 -IB experiments/id-centre-pathmask.py ../inputs` with S19A/retagged.csv and coda-pairs-62225543.csv under that directory. Standard library only. Input digests, primary counts and exact equality of the two nonzero masks are checked.
