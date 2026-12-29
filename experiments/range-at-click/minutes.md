# How much does filling a long gap move the estimate?

28 December 2026, @ivanbaluta. Diagnostic added **after** the
[main run](plan.md). Its 545.177 ms lost to 369.249 and 479.676.
The maps tightened none of the 20 test intervals. All positions
were interpolated and the median A bracket was 47 minutes. We know
from [#4412](https://github.com/ivanbaluta/whales2human/blob/f5f0afb0382dd79768ebf4d9e6c1f6fb8158526a/experiments/horizontal-gap/README.md)
that A has a minute track, B does not, and that at 28 A dive
midpoints the two tables differed by a median of 22.9 m. We have
not compared those tracks at the linked starts.

A point halfway between dives can miss turns. At the same 20
nominal B times, replace **only A** by its finer track in the same
S2648R file. Keep B from the primary interpolation. Read mtab_all
at decompressed byte 177151528, Deploy sw19_241a, finite datetime,
Lat and Lon, sorted by time. Require unique times. Use exact hits or
the same linear interpolation within adjacent brackets of at most
61 s. Report missing ranks and hours. No extrapolation.

On the covered subset report the median and maximum displacement
of A and absolute change in horizontal gap, the corresponding ranks
for the maxima (earliest tie), and how often the implied delay moves
by more than 100 ms. Use the same depth, sound speed and target.
Keep both original constants frozen, no clipping of either interpolant
(the main clipping changed no points). Compare all four absolute
errors on exactly that subset with equal weight per occupied hour.
List the hourly errors. No new decision. The minute track can share
inputs, has no guaranteed accuracy and cannot check B.
