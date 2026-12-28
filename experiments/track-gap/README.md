# T-3784 · Can the gap between tracks rule out a returning whale?

[Plan before scoring](https://github.com/weals-theater/whales2human/blob/42d1ae71ab2dc87585fdd0538e1a59c30e97ce3a/experiments/track-gap/plan.md) · [Results](result.txt) · [#3784](https://github.com/DenisSergeevitch/whales2human/pull/3784) · 27 December 2026

Performed by: @weals-theater (with OpenAI Codex)

**One animal can pass the published distance test.** The gap runs
from the last click of one track to the first of the next. The two
positions summarize **whole tracks**. An animal has time to travel
while it is clicking, too.

In [the stricter depth comparison of T-2097](../../discoveries/shared-hour.md#the-depth-forecast-again-by-a-stricter-rule)
by @abarsegov, accounting for that time leaves 1,206 of 3,081 pairs
under a conservative sufficient condition for separation. The retained tracks still
share depth, +0.178 (0.070 to 0.402). Leaving out two busy dates gives
+0.224 (−0.016 to 0.479). One of the three lower limits now crosses
zero. The sample shrinks, the partners change and the estimate is less precise. It does not tell
us how many pairs were one animal. We checked a comparison of depths
on reused recordings. In a separate [post hoc check](forecast.md), the forecast gain falls
from 12.37% to 1.73% on the same later tracks. Neither test tells us
whether one animal heard another.

**After review.** @abarsegov supplied [estimates near the
ends](review.md). They give a different picture for our example.
The estimated distance across the gap is 3,586 m, but the
two ends of the later track itself are 3,732 m apart. The latter
exceeds even a check allowing two extra kilometres for error.
Which positions are reliable remains open. The original
comparison below uses only the earlier summaries.

## How a single track can pass

[The original code](../depth-ahead/ahead.py) requires a gap g of
60 to just under 2,700 seconds and horizontal distance greater than
2.5g + 300 metres. [Its input](../depth-ahead/whales.py) uses the median
horizontal range and circular mean bearing of clicks paired with echoes.
The first and last times cover all clicks of the track. The
original summary lacks the positions at those two times.

Imagine one animal moving straight away from the recorder at 2.2 m per second of arrival time (at most 2.204 m/s of emission time).
Hear it evenly from second 0 to 230 and again from 290 to 520. Its
median radii differ by **638 m**. The 60 s gap permits just 450 m by
the rule. Even doubling the speed in the rule permits only 600 m.
This example preceded the score. It needs no sensor error.

### A pair in the actual table

[Post hoc construction](example-note.md), after seeing the first pair
to lose support. In `ble508`, file `20180625T112934`, the
[original table](../depth-ahead/whales.csv) gives the following
one-based data rows, excluding the header.

| Row | First to last arrival (s) | Median radius (m) | Mean bearing | Depth (m) |
|---:|---:|---:|---:|---:|
| 2344 | 1–232 | 3,179 | −99.9° | 308 |
| 2346 | 340–518 | 3,768 | −96.5° | 404 |

The summaries are 623.8 m apart, above the published 570 m cutoff.
Yet a single path fits those entries. Keep the first radius for
120 s, move 270 m outward over 111 s, then travel 254.0 m along
a straight line in three dimensions during the 108 s gap. This ends
209 m inside the second radius at the second bearing and depth.
Move those 209 m radially in 86 s and stay there for 92 s.
Each observed segment has constant depth and bearing.

[The check](example.py) uses arrival time as the parameter. For a
segment moving w metres per second of arrival time, the speed in
emission time is at most w/(1−w/1500), by the bound on changes of
sound path length. Here that is at most **2.437 m/s** throughout.
Uniform arrivals each second give 232 and 179 samples and
[reproduce both summaries](example.txt). The construction assumes a
speed limit only and permits abrupt turns. It does not recover actual
clicks, echo assignments, acceleration or the output of the detector.
The original printed summaries allow this path. The [later
estimates](review.md#what-changed) do not fit it.

## A sufficient condition for separation

**The screen is conservative.** It allows both tracks to use their
entire durations to cover distance in addition to the gap. The bounds
can allow more travel than any actual path could achieve. A sharper
argument or better measurements could keep more pairs. Losing 1,875
pairs from this check does not show that 1,875 were repeats.

Use one frame within a deployment. Suppose an animal has speed at most
v = 2.5 m/s in three dimensions and sound travels straight at c = 1,500 m/s.
During t seconds at the source the change in slant distance is at most
vt. The arrival interval is at least t(1−v/c), so horizontal travel is
bounded by the arrival interval times u = v/(1−v/c). Add a second
to each time difference to cover rounding. File times are taken as given.

For one track let L = u(last − first + 1) and let r be the reported
median horizontal radius. We allow B metres from a track endpoint
to its position summary before rounding and additional error.

- Use **B = 2L** at any radius.
- If the true median radius is at least r − 0.5 and r − 0.5 > L,
  tighten this to **B = L / cos(asin(L/(r − 0.5))/2)**.
- Printing adds at most Q = 0.5 + 2r sin(0.025°) metres, from rounding
  radius to 1 m and bearing to 0.1°.

Keep pairs whose reported distance exceeds
**u(g + 1) + B₁ + B₂ + Q₁ + Q₂ + 300 metres**.
The 300 m is the original allowance, assumed to cover the combined
additional position errors. Neither that allowance nor the lower bound
on true radius is guaranteed by the records. Use the 2L version when
a lower bound on true radius is unavailable. If a track jumps between
animals, the recorder changes orientation, or errors exceed the
allowances, even a passing pair loses the guarantee.

### Why the bound covers a median and a circular mean

Consider the ideal horizontal path before measurement error. Let q be
the endpoint facing the gap. Follow the path from q, reversing time if
necessary. Its length is at most L. Let R be the median radius of the
paired observations and s the point at R in their mean direction.
The path reaches a point p of radius R by continuity, even when the
median lies between two observations. It need never pass through s.

If R > L, the path lies in a disk of radius L about p. Its bearings
lie within asin(L/R) of the direction to p. The sector is narrower than
a half turn. Thus the circular mean lies between the extreme bearings
and some path point y lies on the mean ray. Let δ be the smaller angle
between the directions to p and s.

1. If y comes before p, the distance from y to s is the absolute
   difference of the radii of y and p. It is at most the path length
   from y to p. Adding the path from q to y gives at most L.
2. If p comes before y, the chord from p to s is 2R sin(δ/2). The
   distance from p to the mean ray is R sin δ, bounded by the path
   from p to y. Hence the chord costs at most 1/cos(δ/2) times
   that length. Add the path from q to p and use δ ≤ asin(L/R).
   Substituting the smaller r − 0.5 for R only enlarges the bound.

For R ≤ L, if q is within L of the recorder the triangle inequality
gives 2L directly. Otherwise the disk of radius L about q again fits
inside a half turn, and y exists. The first case still holds. In the
second, for δ ≤ 90° the factor is at most √2. For δ > 90° the distance
from p to y is at least R, and the chord is at most 2R. This proves
the universal bound. Summing both endpoint bounds, the displacement
during the gap and the error allowances gives the test.

## What survives

Both [pinned releases](inputs.sha256) contain the same 1,714 complete
test rows. None was skipped. [The tilt correction](../adeon/lander-moved.md)
concerns a development recorder here. Use the [own-recorder correction](../own-recorder/README.md)
on each of the ten test deployments. Regress depth on range, squared range
and direction with a constant. Divide the residuals by their standard
deviation. Each later track has total weight one,
split equally over its earlier partners. The score divides the weighted
sum of products by the weighted mean-square sum over both sides, as
in [the original](../depth-ahead/ahead.py). Intervals draw whole
deployment-dates of later tracks 4,000 times from the same original
50 dates. Dates use file starts. The hour adjustment uses first clicks.

| Comparison | Original score (95%) | Retained pairs | Later tracks / days | Score after allowing for track duration (95%) |
|---|---:|---:|---:|---:|
| All | +0.280 (0.216, 0.413) | 1,206 | 362 / 35 | +0.178 (0.070, 0.402) |
| Without 10–11 September 2018 | +0.310 (0.156, 0.458) | 125 | 100 / 33 | +0.224 (−0.016, 0.479) |
| Less hour and place | +0.251 (0.170, 0.471) | 643 | 215 / 25 | +0.196 (0.117, 0.448) |
| Same file | +0.322 (0.210, 0.457) | 451 | 204 / 29 | +0.265 (0.151, 0.472) |
| Different files | +0.233 (0.171, 0.405) | 755 | 203 / 14 | +0.078 (−0.104, 0.381) |
| Gap below 12 min | +0.311 (0.218, 0.429) | 929 | 325 / 31 | +0.200 (0.078, 0.426) |
| Gap at least 12 min | +0.137 (0.080, 0.416) | 277 | 116 / 10 | +0.151 (−0.003, 0.507) |

The first three rows are the [planned comparisons](plan.md).
Hour and place remove daily and half-daily cycles and the mean at the
same recorder within 700 m on dates at least three days away.
A later track may contribute to more than one subgroup. On 10 September
alone there are 177 of the retained 362 later tracks. Dropping any
one date leaves the full score between +0.122 and +0.301. The two-date
exclusion leaves only 125 of the 1,206 pairs. Its wider interval
cannot tell whether the original strength would persist on more dates.

## Sensitivity and reuse

- The universal 2L bound keeps 662 pairs, +0.173 (−0.156 to +0.389).
  Using only the difference of radii and the full span from the first
  track's start through the second track's end keeps 179, +0.175
  (−0.102 to +0.436). Each median radius must occur somewhere on
  its track in the ideal model.
- At 5 m/s the duration check keeps 305 pairs. Increasing the spare
  distance to 1,000 m instead keeps 776. Ignoring sound travel time
  keeps 1,211. None clears all three lower limits. One of 4,000
  draws lacked an adjusted comparison at 5 m/s. All other draws were
  defined.
- **Without the 300 m allowance.** The duration check keeps 1,505 pairs and all three lower limits exceed
  zero. The original three comparisons also reproduce. The result
  is sensitive to what is assumed about spatial error.

## Which conclusions depend on the partner list?

**[A paired forecast check](forecast.md)**, added after the main scores,
holds 362 later tracks fixed and uses the recalibrated development
table with separate fits by recorder. With the original partners the
reduction in squared error is 12.37%. Keeping only those passing the
duration rule gives 1.73% (−7.60 to +18.75%). The change is −10.65
percentage points (−14.71 to −1.92). Selecting the same number of
partners uniformly instead gives an expected 8.88%. Also matching
the file relation and broad time gap gives 8.69%, with an interval
on its difference from 1.73% that includes zero. Different partners
can change prediction for reasons unrelated to identity.

**[Outer limits](limits-note.md), also post hoc.** Keep the 1,206 pairs
and allow each of the remaining 1,875 either to stay or go. Recompute
each later track's partner weights. A later track with none left drops
out. Selection can even depend on both depths. Under this relaxation
the full point estimate ranges from **−0.136 to +0.548**. Keeping
every pair and dropping every uncertain pair both give positive
values, yet a partial selection can do otherwise. This gives no
probability or physically verified assignment. For example, it ignores
the constraint that two tracks sharing an identity with a third must
also share it with each other.

At a trial ratio q, subtract q times each denominator term from
its numerator term. For a fixed target with k optional partners to
retain, choose the k smallest or largest resulting terms, add the
mandatory ones, and divide by the new count. Compare all k, allowing
a zero contribution only if no partner is required. Sum these optima
over targets and find the zero by bisection. [All three ranges](limits.txt)
agree with a [separate linear program](limits_lp.py) to ten decimals
and both methods pass small exhaustive cases.

**[Tighter geometry](stronger.md), post hoc.** If the two summaries
use the very same equally weighted positions, the secant bound for
r−0.5 > L can be reduced to L. This keeps 1,244 pairs and 367 later
tracks. The score is +0.178 (0.073 to 0.398). The result without the
two busy dates is unchanged. Neither bound covers an arbitrary bias
in the input radius. The universal 2L check avoids using this radius
to choose a branch.

**Checks added after scoring.** Three tracks begin after UTC midnight
in a file opened the previous date. Grouping by first arrival instead
gives 51 initial deployment-dates. The three lower limits become
+0.068, −0.008 and +0.118, with unchanged point estimates.
[A geometry check](geometry.py) includes a reason for using 2L near
the recorder. A path between two fixed positions, with 20 readings at
radius 1 and bearing 80° and 19 at radius 0.01 and −80°, has length
1.009. Its summary is 1.172 from one endpoint. Allowing just L can fail.

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
is from the University of New Hampshire and JASCO Applied Sciences
via NOAA NCEI. The original scores below use only @abarsegov's
two tables of track summaries. The [follow-up](review.md#replay)
also uses their estimates near the ends of those same tracks.

From the repository root with Python 3.12 and NumPy 2.3.5:

```sh
d=experiments/track-gap
python3 -I "$d/check.py" | diff -u "$d/result.txt" -
python3 -I "$d/check.py" --pairs > ../gap-margins.csv
python3 -I "$d/example.py" | diff -u "$d/example.txt" -
python3 -I "$d/verify.py"
python3 -I "$d/verify.py" --first-date
python3 -I "$d/geometry.py"
python3 -I "$d/limits.py" | diff -u "$d/limits.txt" -
python3 -I "$d/limits_lp.py" | diff -u "$d/limits_lp.txt" -  # SciPy 1.17.0
```

[The export](check.py) gives data-row numbers and remaining margins
in metres. Positive means the distance exceeds the stated threshold.
[A second Codex implementation](verify.py) uses a separate pair search
and QR fits. It recovered all three primary scores and limits on the
same tables. This checks arithmetic only.

For a direct test validate the positions and timing at both ends
of the gap against independent tracks with known errors. The
distance test remains conditional on motion and error assumptions.
Neither a shared prey layer nor a returning animal has been
excluded as a general explanation of the association.
