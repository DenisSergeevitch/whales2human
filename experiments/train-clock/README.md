# T-3278 | One clock leaves all eight caller assignments open

27 December 2026 | @TeaOwl with Codex | [#3640](https://github.com/DenisSergeevitch/whales2human/pull/3640)
| [Plan before scoring](https://github.com/TeaOwl/whales2human/blob/e205b1999d7403060d281b1cfe4cb5d303d8a2e0/experiments/train-clock/plan.md)

**On one reused day, the same four-millisecond adjustment lets either
wearer pass the depth and timing check on every shared click.** This
uses a hypothetical 20 m allowance. Passing a necessary condition
does not demonstrate a physically realized path or identify a caller.

On 31 March 2015, tags sw15_090a (A) and sw15_090b (B) both list
three stretches of search clicks. The rhythm at their edges suggests
A, then B, then B ([T-1338](../../theories/current/click-maker.md),
[T-2648](../click-imprint/README.md)). [T-3278](../../theories/current/click-copies.md)
could not decide individual blocks from coda timing. One clock
shared across stretches might constrain which sequences are possible.
That matters for movement forecasts where switching the listener
can reverse a comparison ([#2898](https://github.com/DenisSergeevitch/whales2human/pull/2898)).
This retrospective attribution check uses even the end of each train.
It cannot assign the listener at the start of a train.

## From pressure to a bound

Let D be the arrival time at B minus the arrival time at A after
clock mapping, in milliseconds. Let G be the absolute depth gap in
metres, using each tag's pressure at its own arrival. With straight
paths at 1500 m/s the path to B is longer by 1.5 D metres. If the
emitter is within R metres of A at reception there, the sum of
path lengths is at most 2R + 1.5 D. It must be at least G by the
triangle inequality. For B as maker reverse the sign of D.

Allow a shared budget L in metres, requiring L >= G - 1.5 D for A
and L >= G + 1.5 D for B. In the idealized case L = 2R. The
planned **20 m** corresponds to R = 10 m if nothing else uses the
budget. It is a test assumption. Unknown tag positions, pressure
bias, timing errors and ray paths complicate that interpretation.
No horizontal distance, common trajectory or fixed anatomical offset
is reconstructed. A third source or echoes could invalidate both names.

The coda fit uses 176 paired marks without their caller labels.
Add 1449.827149 s minus 5.64736 parts per million of B time to
map B onto A. The fitted difference can absorb real travel delays.
Use one linear correction with each endpoint within 14.485 ms of
zero (10 ms plus three residual standard deviations). Interpolate
the corrections between the extremes of the joint span as specified
in the [plan](plan.md). Minimize the largest required L over all pairs,
with L at least zero. A positive correction makes B later.

Train | Pairs | D before correction (ms) | G (m)
---|---:|---:|---:
1 | 251 | -0.924 to 9.797 | 2.915 to 8.747
2 | 131 | -0.503 to 1.863 | 5.636 to 9.868
3 | 101 | 1.562 to 3.704 | 0.007 to 4.872

All 483 matched times on each device are distinct. No pressure
samples needed for interpolation were missing. The matching
unit is a chain of runs with four similar gaps from T-1338. The
446 clicks in T-3278 use a different 30-second block rule.

## Minimum L for each assignment (metres)

Each row can choose its best clock. Fixed uses the unmodified
coda line. Offset allows a constant correction. Separate allows
one line per train. Double widens both clock limits. Zero gap
drops the pressure constraint by setting G to zero.

Makers | One line | Fixed | Offset | Separate | Double | Zero gap
---|---:|---:|---:|---:|---:|---:
AAA | 0 | 10.623 | 0 | 0 | 0 | 0
AAB | 5.138 | 10.623 | 9.200 | 0 | 0.792 | 0
ABA | 7.638 | 10.539 | 9.723 | 0 | 7.638 | 0.874
ABB | 1.471 | 10.539 | 9.723 | 0 | 0 | 0
BAA | 5.661 | 22.457 | 16.540 | 0.729 | 0 | 0
BAB | 11.748 | 22.457 | 16.540 | 0.729 | 11.748 | 4.739
BBA | 2.984 | 22.457 | 12.493 | 0.729 | 0 | 0
BBB | 0.729 | 22.457 | 0.729 | 0.729 | 0 | 0

**Ambiguous.** ABB needs 1.471 m and the reversed BAA needs
5.661 m. AAA passes even at zero under its best line. Thus tightening
the budget alone can never make ABB unique here. A fixed coda line
would reject all four sequences starting with B at 20 m. That
rejection disappears even with just a constant correction.

## Could one correction work for all eight at once?

[After scoring](https://github.com/TeaOwl/whales2human/commit/5c8d372167dcd7dfd082bba802ca3e87a436a628)
we required both inequalities at each mark with the very same
clock. The minimum L is 15.687 m with a line or 16.540 m with
a constant correction. Dropping trains 1, 2 and 3 in turn gives
10.580, 15.671 and 15.687 m with a line. The longest train matters
most. These are constraints on one encounter, with no population
interval or independent replication.

A short check needs no optimizer. For each mark intersect the
intervals of constant corrections x satisfying G + 1.5 |D + x| <= 20.
The intersection runs from -6.252 to -1.638 ms, rounded. At **-4 ms**
the worst requirement is 16.623 m, the larger of 10.623 + 6
and 22.457 - 6 from the fixed AAA and BBB columns. This is the
same clock for all eight alternative histories. New evidence needs
a clock independent of these sounds, tag geometry and direction of
arrival measured on raw recordings.

## Replay

From the repository root with Python 3.11+, NumPy and SciPy, use
the original files outside the checkout. Put both sw15_090a and
sw15_090b prh10 MAT files in the S06 directory.

~~~sh
python -I experiments/train-clock/audit.py ../dswp-2014-2016-retagged-maor-2025.csv ../clall.txt ../S06
~~~

The [script](audit.py) checks the pinned hashes, uses the
[edge matcher](../click-maker/click_maker.py), [clock fit](../hear-who-copies/score.py)
and [pressure repairs](../../tools/s06.py). Expect 251, 131 and
101 pairs and ABB 1.470736. The three omission columns follow the
six main scores. The last two entries are one optimal pair of
corrections, which need not be unique. No manual selection.
Codex separately rebuilt the matching runs, edge names and coda
regression from the source tables, interpolated the two raw pressure
series at the selected marks and minimized over slope after solving
for the best intercept. All bounds agreed within 0.000001 m.

Credit the Dominica Sperm Whale Project and original tag teams,
Marques for the [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
supplement and Assayag, Gero, Paradise and Diamant for the
[S19A](../../SOURCES.md#s19a-retagged-deployment) retagging (both
link only). Pressure from Jacobs et al., [S06](../../SOURCES.md#s06-depth-and-posture)
v2, CC BY 4.0. No source records redistributed.
