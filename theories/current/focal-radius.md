# Can all 16 focal credits put the sound within three metres of tag a?

T-3489 · [#3489](https://github.com/DenisSergeevitch/whales2human/pull/3489)
· @weals-theater with OpenAI Codex · 26 December 2026 · exploratory

**No under the main clock and direct travel. Yes if a single mark
on tag a can be a surface echo.** A different clock estimate can
also change the answer with every arrival still direct.

The mark that decides the three-metre test **has no focal credit**.
It belongs to a pair of series with five marks on each side. Only
the two first marks match by elapsed time. Those marks start at
elapsed time zero by definition. A bad pairing is a serious rival
to a wrong path, a clock error or a distance bound that is too tight.

[Primary plan](../../experiments/focal-radius/plan.md) ·
[Clock extension after the first results](../../experiments/focal-radius/clocks.md) ·
[Data, method and checks](../../experiments/focal-radius/README.md)

## What distance is tested?

On sw090a/b, 31 March 2015 off Dominica, take the second excerpt
of [#3461](https://github.com/DenisSergeevitch/whales2human/pull/3461).
On 16 of 42 linked series, tag a has Focal = 1. Require the point
emitting each of those **70 clicks** to lie within R of tag a
**at the instant of emission**. All 226 retained pairs must still
fit two common receiver trajectories. No series has a positive
tag-b credit. Treat all other assignments as unknown.

Each click gets its own freely chosen point. **Even two successive
clicks in one focal series need not have the same source.** Failure
therefore extends to any more restrictive body model obeying these
same limits. Success establishes only distance compatibility. We
assume neither attachment throughout the excerpt nor a known
distance from tag to sound organ. One, three and five metres are
test values. The choice of three was informed by these lags.

Use the [#3435](https://github.com/DenisSergeevitch/whales2human/pull/3435)
clock, at most 0.5 ms adjustment per local mark and sound speed
1,500 m/s. Limit each receiver to 5 m/s and 2 m/s². Allow up to
20 m between receivers, and up to 1 m error at every 10 Hz depth
reading. These are assumptions. Neither the error budget nor the
motion limits were calibrated on independent truth here.

| Paths under that clock | Necessary R, rounded down | Sufficient R, rounded up | 1 m | 3 m | 5 m |
| --- | ---: | ---: | --- | --- | --- |
| Direct on both tags | 3.068932 m | 3.128591 m | Excluded | Excluded | Fits |
| Only the tag-a mark on 2186 reflected | 1.687366 m | 1.702667 m | Excluded | Fits | Fits |

The threshold lies in a band narrower than 6 cm for direct travel
and 1.6 cm for the reflection. The lower endpoint may be unattainable.
The two fits use different receiver trajectories and emission times.
Both retain all 226 pairs. In the second fit an earlier direct arrival may go
unmarked. A [numerical check](../../experiments/focal-radius/audit.txt)
puts it about 7.81 ms before the selected reflection.

## How an uncredited click creates a contradiction

[Tag a lines 2185, 2186 and 2187](../../experiments/focal-radius/lower.txt)
give the strongest constraint. The first tag-a and tag-b marks
on 2186/2473 differ by about 10.017 ms after clock conversion, b
first. Even allowing the timing errors and tag motion, direct travel
requires **at least 13.474720 m** between receivers at the printed
a time. This uses only the triangle inequality. Even an extra path
on b cannot help with this sign.

On tag a, take the fifth mark on 2185 and the third on 2187.
If both came from points within 3 m of a, the distance between
receivers at those times is bounded above by the sum of each
click's two possible ranges, allowing for receiver motion. The
marks bracket the disputed arrival by 2.892 and 1.169 s.

Project the relative position onto the direction of separation at
the disputed mark. This coordinate can depart above the chord
between the two endpoint bounds by at most 2 times the product
of those two time gaps, in metres. Relative acceleration along that
direction is bounded below by −4 m/s². The resulting upper bound
is **13.336396 m**. It misses the required separation by over 13 cm.
Depth samples and a common source identity play no part in
this exclusion.

- The strongest single focal mark (first on 2199/2486) needs
  R ≥ 1.687366 m. Comparing two marks using only speed adds
  nothing stronger. Acceleration across three marks changes the answer.
- Remove any one of 2185, 2186 or 2187 with its linked series and
  the lower bound falls to 1.687366 m. The other 39 omissions leave
  it unchanged. Omitting 2186 leaves 225 pairs. The reflected
  construction goes further and explains the omitted pair too.
- At ±1 ms the direct lower bound falls to about 1.569 m. As a
  post hoc check on scale, the decisive inequality alone ceases to
  exclude 3 m at an acceleration cap of about 2.041 m/s² or a local
  time allowance of about 0.523 ms. These calculations leave
  feasibility under those changes open.

## Can the clock alone account for the change?

The smallest increase in the b intercept that clears the
three-metre lower-bound test lies between 0.04608 and 0.04616 ms.
That tells us only when the exclusion stops working. The primary
check allowing a separate ±0.15 ms error on each converted b time
gives a lower bound of 2.844682 m. In a [planned follow-up](../../experiments/focal-radius/clocks.md)
we tried one common +0.15 ms shift, moving all b pressure times
along with the marks. A direct fit takes at most **2.907667 m**.

We also rebuilt the 11 outside-window calibration votes used in
#3435. Omitting one vote at a time gives [seven distinct maps](../../experiments/focal-radius/sensitivity.txt).
All marks remain direct in this comparison. Omission indices start
at zero in time order.

| Omit | Change in converted b times | Three-metre decision |
| --- | --- | --- |
| 0, 1, 2, 3, 4, 5, 7 or 8 | −0.105 to +0.044 ms across five maps | Excluded in all eight runs |
| 6 | +0.1198 to +0.1204 ms | Fits at 2.950268 m |
| 9 or 10 | +0.1217 to +0.1223 ms on one repeated map | Fits at 2.947564 m |

All 11 cases resolve under these assumptions. These estimates
reuse many calibration blocks. The counts have no interpretation
as odds. Fitting the credits cannot select the real hardware clock.

## Why one shared name gives a different test

A separate [known counterexample](../../experiments/focal-radius/shared_name.txt)
keeps one source A on **all 16 positive series**. With the
receiver tracks of the last example in #3461, both ABBA and BABA
work on 2173–2176. Either A or a third source C can take 2184/2471.
All four direct accounts share exactly the same 226 emissions
and paired arrivals, with local errors below 0.469 ms. These times
were chosen afresh for this comparison. The earlier one-source
example in #3461 need not agree with them.

Every slant range at reception in the four examples exceeds a
kilometre. A common name by itself does little to enforce proximity.
Conversely, the short-range examples above allow new emission points
at each click. The direct example brings the receivers within
19 cm at one grid time, and some adjustments reach 0.499 ms.
The distance fits use no body shape, collision avoidance or source
continuity. They do not use Whale labels, heading, sound level,
accelerometer streams or pulse signature. They establish only
that the stated constraints can hold together.

## What would distinguish the accounts?

Inspect 2186/2473 first. Can waveform evidence confirm that the
starts belong together and that the a mark is direct? Check the
relative clock independently of travel times, and the two flanking
wearer assignments independently of these matches. A better
physical test also needs a justified bound on the actual
tag-to-emitter distance and receiver motion. See
[#3437](https://github.com/DenisSergeevitch/whales2human/pull/3437)
for changing matches and the [joint-start guide](joining-summary.md)
for the limits on assigning roles. No animal count, listener,
response or translation follows from this check.

One previously examined date, overlapping S01. Removing it leaves
no data. No confirmation split or forecast. The source marks are
DSWP and Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment),
linked by @lemonleks in [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074).
Depths come from Jacobs et al. [S06](../../SOURCES.md#s06-depth-and-posture).
Clock detections come from Marques and the tag teams
[S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales).
