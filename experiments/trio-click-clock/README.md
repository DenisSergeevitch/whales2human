# T-3655 · Norwegian click-list timing

[Result](../../theories/current/trio-click-clock.md) · [Initial plan](plan.md)
· [Additional plan](addition.md) · [Depth output](output.txt)
· [Boundary output](boundary.txt) · [Independent count](check.txt)

Run from the root with Python 3.11+ and NumPy. Keep both files outside
the checkout. No manual matching or other branch required.

```
python -I experiments/trio-click-clock/audit.py clall.txt experiment_clean.RData
python -I experiments/trio-click-clock/boundary.py clall.txt experiment_clean.RData
python -I experiments/trio-click-clock/check.py clall.txt experiment_clean.RData
```

* [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales),
  Tiago A. Marques supplement f35af43 and original Norwegian tag teams.
  Use sss, z and tag in clall.txt. Separate data terms unclear, local
  analysis only. No detection rows redistributed.
* [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals), Burslem,
  Miller and Isojunno with 3S field and acoustic audit teams, OSF v1,
  CC BY 4.0. Use sound labels, duration, tag seconds and GMTtime plus
  mtab_all minute depths and times. The [#2960 reader](../transit-dive-boundaries/score.py)
  pins both hashes and supplies the original depth screen. The sound
  vector reader is from [#2648](../click-imprint/intervals.py). Only
  primitive vectors are read from the archive.

## Design

Same three tags sw05_199a/b/c as [#3649](https://github.com/DenisSergeevitch/whales2human/pull/3649)
and [#3652](https://github.com/DenisSergeevitch/whales2human/pull/3652).
One encounter spanning midnight, no biological validation split.
Use median GMTtime minus tag time per tag. Merge touching or overlapping
positive RC intervals. Locate run 153 and SC rank 7 by start order
from one. No source assignments are made. This is a retrospective
audit. No behavioral forecast or claim about an absent response.

The three lists have 7,252, 22,212 and 28,882 rows with finite depths.
The original screen finds 57, 190 and 229 near-minute matches.
Exclude 1,019 clicks and 20 minutes within 600 s of the 199c end
before fitting. Split minutes at each tag's full minute midpoint.
Decoys use other tags' elapsed minutes with the same exclusion on c.
Each minute votes once if its nearest click within one second is within
3 m. Break ties by median absolute discrepancy, smaller absolute shift
then signed shift. A runner is at least five seconds away from the winner.
Quarter diagnostics use four consecutive groups of minute rows before
the exclusion. Signed error is click depth minus minute depth.

On 199a all 57 matches fall in quarter one, leaving no second-half
comparison at zero shift. The reverse search on a has no support and
prints the default tie winner zero. On 199b the selected -1 s gives
16/16 and 176/176 within 3 m. Its first half fails the 50-match floor.
The original whole-record 199b check still passes.

For boundaries, split full distinct click lists at gaps outside
[0.3,2] seconds. Count starts and ends of trains of at least four.
Drop boundaries in the 199c exclusion window, assign remaining ones
to halves before adding shifts. Compare ordered lists from the left,
discarding a point only if too early for any remaining partner,
otherwise pairing the first compatible two. Exchanging crossing
matches preserves feasibility, so this maximizes the count. The local
window in audit.py instead restricts marks before forming trains.
An end qualifies within 1 s in that window at zero shift but not -7 s.

The independent check uses the same archive vectors. It reads 199c
clicks separately, tabulates nearest depths once per candidate second,
builds RC ends by counting open intervals, and pairs from the right.
It verifies both 199c shift winners and its ending counts at 0.5 s.
All timing controls share recordings and possibly annotations.
