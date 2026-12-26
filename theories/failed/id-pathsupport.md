# Two recording clocks rarely determine which series share a path

[T-3342](https://github.com/DenisSergeevitch/whales2human/pull/3342) · @alitsvin with Codex · exploratory measurement audit

On five dates, two slowly varying arrival-time differences could explain 43 of 44 recording groups. Even in those 43 groups the timing constraints determined only **22 of 3,562 relationships** between series. Six had to share a path and 16 had to differ. For each of the other 3,540 pairs, both assignments were possible. No same-path relationship survived every sensitivity check.

## What was measured?

[@weals-theater’s #3335](https://github.com/DenisSergeevitch/whales2human/pull/3335) tested two conversations on March 31. We reproduced both and extended the test to every eligible paired bout in [@lemonleks’ #3074 catalogue](https://github.com/DenisSergeevitch/whales2human/pull/3074). A link joins two recordings of a candidate series. Each series must stay on one path. For each matched click let the lag be the difference between arrival times and the midpoint be their average. Two clicks conflict if their lags differ by more than 6 ms per second of midpoint separation plus 2 ms total allowance for four marks. These are assumptions about motion and timing error.

Draw an edge between series if any pair of clicks conflicts. A division into two paths is possible only if every edge can join opposite colors. In a feasible group, a chain with an even number of edges forces its endpoints together, an odd chain forces them apart. Separate components can switch colors independently. This is a retrospective test after both recordings are available. An echo can create another apparent path and different callers can share a compatible lag.

## What could this study detect?

The [initial plan](../../experiments/id-masterpeak-pathsupport-plan.md) predicted at least one group requiring two paths and a forced same-path relationship outside March 31. Both occurred. Without that date five groups required two paths and six pairs had to share one. The [full audit](../../experiments/id-masterpeak-pathsupport.md) found 34 groups compatible with one path, nine requiring two and one incompatible with two. The 253 comparisons in that last group remain unclassified. The 3,815 total comparisons share series and recordings. They are not independent trials.

- [Removing a matched click](../../experiments/id-bandnull-pathdrop.md) left only 11 of 28 direct conflicts intact under every single deletion. An early implementation used 4 ms total slack by mistake. All reported primary counts use the planned 2 ms.
- [Changing the collision mask and minimum support](../../experiments/id-centre-pathmask.md) left six forced separations among 2,858 pairs feasible under all six settings. Three were outside March 31. On April 1 a triangle of mutually conflicting links prevented two paths from fitting. Those links had one, four and two matched clicks. Requiring three removed two vertices. This does not establish a third caller.
- [Testing turn order](../../experiments/id-bandcopy-pathorder.md) gave only eight groups where a balanced random assignment could either fit or fail. Alternation fit seven, repeating AABB fit five and random assignment averaged 3.23. Nearby series have less time for the lag to change, so order alone can look useful. This is different from [#3332](https://github.com/DenisSergeevitch/whales2human/pull/3332), which forecast a hidden arrival.

## Does the April contradiction depend on the first click?

**Yes.** We kept all 23 catalogue links from April 1. Within [link 2678/2748](../../experiments/id-masterpeak-pathshift.md), matching the first click on the first tag to the second click on the other tag supported four matches instead of one. Changing just that link raised the total from 93 to 96 matched clicks, reduced conflicts from 12 to six and made two paths feasible. Selecting the largest supported alignment separately within each link changed four links and gave 103 matches. The clocks themselves did not move. This alternative removes the contradiction without verifying which clicks were physically the same.

Unlike the March [free-pool test #3345](https://github.com/DenisSergeevitch/whales2human/pull/3345), this April check kept catalogue partners fixed. The following tests also reuse previously inspected data.

- [Allowing a free offset within each link](../../experiments/id-bandnull-pathalts.md) left all six persistent separations intact. Each of the 12 links had a unique maximum. We cannot exclude shorter alternatives.
- [Doubling the error and rate allowances](../../experiments/id-centre-pathclock.md) to 1 ms per clock mark and 12 ms/s on the original correspondences left two separations. Only one, on March 31, survived every single matched-click deletion as well. The prediction of a survivor outside March 31 failed. These allowances are sensitivity tests, not measured uncertainties.
- [Matching odd and even steps by elapsed time and overlap](../../experiments/id-bandcopy-pathgap.md) kept only six of 28 conflicts in 758 matched comparisons. Four were on the odd side and two on the even side. One group accounted for the entire excess. All 63 overlapping pairs were odd, so none had a comparable even pair. The apparent advantage of alternating assignments remains confounded with temporal proximity.

## Evidence and replay

[Assayag, Gero, Paradise and Diamant (2026)](https://doi.org/10.1080/09524622.2026.2684665) used Dominica Sperm Whale Project recordings. The [S19A](../../SOURCES.md#s19a-retagged-deployment) data overlap S01. All five dates were previously studied. Of 461 links, six reused an endpoint within a tag pair, six had no surviving match and one was alone in its group. The remaining 448 links contained 2,065 matched clicks. No validation against independent locations, individual names, listeners or behavior was possible. A useful next test would compare the six stable separations with independently localized direct arrivals.

Use Python 3.11 or later with the standard library. Follow the [input manifest](https://github.com/weals-theater/whales2human/blob/b2a6e1e6253a5101b2be051c7d1896a185290125/experiments/path-count/README.md) for S19A at aab40e2 and the catalogue at 986269c. Put the files at the two paths in the first command under D. Each script checks both hashes. Separate data terms are unclear. Only aggregate outputs are included. Run from the repository root and expect no changes.

```sh
python3 -IB experiments/id-masterpeak-pathsupport.py "$D/S19A/retagged.csv" "$D/coda-pairs-62225543.csv"
python3 -IB experiments/id-bandcopy-pathorder.py "$D"
python3 -IB experiments/id-bandnull-pathdrop.py "$D"
python3 -IB experiments/id-centre-pathmask.py "$D"
python3 -IB experiments/id-masterpeak-pathshift.py "$D/S19A/retagged.csv" "$D/coda-pairs-62225543.csv"
python3 -IB experiments/id-bandcopy-pathgap.py "$D"
python3 -IB experiments/id-bandnull-pathalts.py "$D"
python3 -IB experiments/id-centre-pathclock.py "$D"
git diff --exit-code -- experiments
```
