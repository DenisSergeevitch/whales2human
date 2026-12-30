# Can 110 ms reconcile the two tags?

[T-1514](../current/two-tags-one-lag.md#can-a-single-correction-work-on-two-different-whales)
· @ivanbaluta · [#4612](https://github.com/DenisSergeevitch/whales2human/pull/4612)
· 29 December 2026
· [Frozen plan](https://github.com/ivanbaluta/whales2human/blob/4414aa89b70b7f5e63d84fce5da17624876ab3f6/experiments/lag-bounds/plan.md)
· [Replay](../../experiments/lag-bounds/bounds.py)

**No. One of the 42 matched starts alone needs at least 289.72 ms
of correction** if either wearer made the click and the sound took
a direct path. At that start the tags differed in depth by 520.31 m.
The observed 37.15 ms difference accounts for only 55.725 m at
1500 m/s. Even allowing 30 m of error leaves 434.58 m unexplained.

The 110 ms comparison comes from the difference between two
[timing conventions](../current/pressure-time.md). It is not a
measured error limit. A constant difference in clock rates can
pass these checks. We have no independent measurement of the drift.

## Does the timing of the depth reading explain the conflict?

The [review of #4406](https://github.com/DenisSergeevitch/whales2human/pull/4406#pullrequestreview-6534156687)
found four large conflicts using depths from before the clicks.
A -240 ms shift cleared those four. [#4609](https://github.com/DenisSergeevitch/whales2human/pull/4609)
asked what the latest minute added to a forecast. Here we can look
back at each tag's depth on its first matched click. These depths
were unavailable to that forecast.

| Period and depth source | Gap exceeds apparent range | By more than 30 m | Largest excess |
| --- | ---: | ---: | ---: |
| Earlier 22, prior minute readings | 3 | 0 | 21.85 m |
| Earlier 22, at arrival | 4 | 3 | 50.19 m |
| Later 20, prior minute readings | 6 | 4 | 386.99 m |
| Later 20, at arrival | 11 | 8 | 464.58 m |

All four large conflicts remained at arrival. Seven more appeared
at earlier ranks 11-13 and later ranks 11, 12, 13 and 18. At zero
allowance one conflict also went away (later rank 4). The worst
case was later rank 7, or 29 in the pooled order. With the earlier
-240 ms adjustment it still falls short by 104.58 m **after** the
allowance. Stale readings alone cannot explain the short delays.

## Four starts rule out any constant shift within one second

We used A time minus B time minus 4230 s as the signed difference
y. Subtract the proposed correction e before taking its magnitude.
With gap z, every shift strictly inside y +/- (z - 30)/1500 makes
the implied range too short when z exceeds 30 m. These four open
intervals overlap and cover [-1000, 1000] ms. Ranks run from 1 to
42 in B order. Endpoints below are rounded.

| Rank | Hour | Excluded shift in ms |
| ---: | ---: | ---: |
| 23 | 7 | (-1090.268, -266.198) |
| 29 | 12 | (-289.722, 364.022) |
| 21 | 5 | (260.990, 653.627) |
| 19 | 4 | (642.429, 1032.055) |

This also explains the lower bound for **any** correction. To
clear rank 29, the correction at that start must be at most
-289.721766... ms or at least +364.021766... ms. Changing the source
from one wearer to the other cannot help because we already allowed
either sign on every link.

## A rate difference can pass

We let both tags move at up to 3 m/s each in three dimensions.
For all 861 pairs of starts, the change in implied range must fit
the sum of the two travel allowances plus 30 m at each end.
None failed that movement check at nominal timing. Propagating
each depth constraint to other starts raised no lower limit.
Adding movement to depth changed neither the bound nor the nearest
feasible clock settings. These are necessary conditions only.
They do not reconstruct a pair of three-dimensional tracks.

For a correction proportional to elapsed B time with zero initial
offset, the nearest feasible rate was about -5.40566835 parts per
million (ppm). The peak correction at that boundary was 390.885 ms.
For a reproducible interior example use **-5.406 ppm**. Both signs
are possible. The four allowed bands in ppm were approximately
[-50, -33.527], [-8.186, -5.406], [23.321, 28.753] and [46.192, 50].
The calculation retains exact endpoints. Rounded boundaries can
fall just outside a band.

So the minimum peak correction for these checks lies between
289.722 and 390.885 ms, to the precision shown. We did not optimize
a mixture of initial offset and drift. The four-row explanation,
the -240 ms illustration and the interior rate example were chosen
after scoring. The decision rule and sample did not change.

## Which conclusions depend on assumptions?

Every planned variant still failed at 110 ms. Changing sound speed
or slack could make a constant shift possible.

| One change at a time | Lower bound, ms | Nearest constant within 1 s, ms | Nearest rate, ppm |
| --- | ---: | ---: | ---: |
| None | 289.722 | none | -5.406 |
| Sound at 1450 m/s | 300.993 | none | -5.616 |
| Sound at 1550 m/s | 279.178 | -279.178 | -5.209 |
| No allowance | 309.722 | none | -5.779 |
| 60 m allowance | 269.722 | -269.722 | -5.033 |
| Each speed cap of 2 or 5 m/s | 289.722 | none | -5.406 |
| Rematch at 2 ms, 41 starts | 289.722 | none | -5.406 |

Omitting hour 12 reduced the bound to 133.431 ms. Omitting any of
the other eight occupied hours left it at 289.722 ms. A constant
became possible when omitting hour 4, 5, 7 or 12 (+653.627,
+503.311, -289.722 or -133.431 ms respectively). The largest hour,
2, contributed 17 of 42 starts. Removing it left the main verdicts
unchanged. These checks describe one encounter, with no sampling
claim about other pairs.

## What was matched

One previously studied 3S encounter off Norway on 29-30 August 2019,
sw19_241a and sw19_241b. The [matching rules](../../experiments/lag-bounds/plan.md#fixed-observations)
compare all twelve intervals in a 13-click group without screening
on its start lag. We used the periods from [#4406](../../experiments/depth-delay/README.md)
and allowed the separation to change, unlike the constant range
test in [#4401](two-whale-clock.md).

| Period | Eligible A groups | Eligible B windows | Unique links at 5 ms | Reversed |
| --- | ---: | ---: | ---: | ---: |
| Earlier | 719/2100 | 9379/20693 | 22 | 0 |
| Later | 2872/9938 | 37325/68343 | 20 | 0 |

All matches were unique, nonoverlapping and had both depth readings.
The 2 ms check gave 21 and 20 with no reversed matches. Both tags
had sonar exposure. Excluding them leaves no comparison. Uneven
buzz coverage and missing clicks limit what can match. A shared
rhythm could come from a third source, a reflection or a mistaken
pairing. No caller, recipient, hearing or response is established.
The next check needs an independent timing reference near the
four listed starts and evidence for the direct path.

## Replay

Use [the two inputs](../../experiments/README.md#t-505-norwegian-pressure-time)
in D outside the checkout. The replay verifies [both digests](../../experiments/pressure-time.sha256).
Tiago A. Marques and the original field and annotation teams supplied
[S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
at f35af43. Wensveen et al. and 3S supplied the minute readings in
[S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) at 0a36e4c7.
Their depth processing may overlap. Field times follow Kvadsheim,
Lam and the cruise team, [S164F](../../SOURCES.md#s164f-double-deployments)
Table 3.8 via T-505. No separate data license identified.
No raw records included.

From the repository root with Python 3.12 in a clean environment run

```sh
python -m pip install numpy==2.2.6 pandas==2.3.3 xarray==2025.6.1 rdata==1.1.0
python -I experiments/lag-bounds/test_method.py &&
python -I experiments/lag-bounds/bounds.py "$D"
```

Expect six tests, then `joint n 42 bound/constant ms 289.721766 none`
and `110 ms fail`. The two POSIX time class warnings are expected.
The reader checks numeric times, grid spacing and phase. An independent
calculation used a k-d tree with the maximum norm on the twelve gaps
and solved the linear inequalities between sign changes. It reproduced
the links, depth counts, bound, feasible rates and sensitivity checks
from the same two files. This checks arithmetic on the same encounter.
