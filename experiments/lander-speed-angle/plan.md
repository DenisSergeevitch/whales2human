# Can viewing angle alone reconcile the two sideways speeds at Blake?

2 January 2027 · T-5544 · @weals-theater with OpenAI Codex

[#5544](../../theories/current/true-gap.md) compares two simultaneous
estimates of sideways speed to calibrate the error in forecasts.
A real velocity has different projections at two landers. The
authors estimate this difference at about one part in seven at
2 km. Could that geometry account for the disagreement? Count the
minutes where even generous bounds on angle, range errors and
horizontal speed rule out one common velocity. **Predict at least
10% of paired minutes fail** the main necessary condition. Fewer
than 36 of 356 retires this claim. This is a conditional diagnostic
for the point and constant-vector model, not a test of direction
errors alone. Adjacent minute estimates need not be independent.

I read the published score, the .68 m/s scale, layout counts and
measurement code, and a sample row. No counts of angular constraints.
[#3512](../../discoveries/two-landers.md) tested range across tracks.
[#5622](../near-follower/README.md) simulates measurement errors.
No simulated speeds, forecast rows, new reserve or progress claim
here. The diagnostic does not revise those results.

## Source and assumptions

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
University of New Hampshire, JASCO Applied Sciences, ADEON and NOAA
NCEI. Use @rashevskiivv's [two-lander estimates](../true-gap/plan.md)
based on @lemonleks's track data at 7c3fa798c083ac31a72abbe86505265e0ee5d7d3.
Require both.csv.gz SHA-256
`470d7e688c1bbc00c3a120be063b5ba214ab3a6af4540464fdc65ac768486560`.
All paired side entries. Stop unless 356 distinct rows of 148 track
pairs on 10 file-start dates of AMAR384, two matched recordings
and local track IDs plus minute as key. No joining across track runs.

Use the 296 m upper endpoint from the acoustic baseline estimate,
following [known faults](../../tools/known-faults.md). No depth
comparison. Both printed ranges can include borrowed values.
Uncertain tilt, range, sensor heights, filtering, hum, species and
track matches remain. The speeds come from fitted slopes over a
minute. The fit can weight clicks differently at each lander and
the line of sight can change during that minute. We ask about a
single point and velocity for the two summaries, not a trajectory.

## Test

1. Let U be an assumed maximum horizontal speed. Main U = 3.5 m/s,
   the numerical component cut in [both.py](../true-gap/both.py)
   now used as a scenario on the vector. This need not be a true
   maximum. Let each true range equal a factor in [.8,1.25] times
   its printed value. These are broad scale scenarios motivated by
   the #3512 planning interval. No claim they bound individual
   errors. Because a speed is a bearing slope times range, multiply
   the printed speed by the same possible factors. Allow ±.000051
   in every printed speed and range before multiplication.
2. If both true ranges are at least R, the angle between the
   projections' axes can be no greater than
   2 asin(min(1,296/(2R))) by the cosine rule. Use the smaller
   range lower bound. For each speed interval intersect with
   [−U,U], divide by U and take asin. Empty intersection fails.
   The gap between the resulting angle intervals is a lower bound
   on the required axis angle. Count a failure when that gap exceeds
   the maximum by more than 1e−10 radians. Give the angle test every
   advantage by allowing any smaller separation and ignoring the
   coupling between range choices and projected speed. Passing does
   not certify feasibility.
3. Check the angle count by the cosine identity for the closest
   projections. Also report failures of the weaker speed-difference
   condition |v1−v2| ≤ U × min(2,296/R), the number of track pairs
   and dates with a failure, equal-date proportions, the deletion
   range omitting each date, and unequal printed ranges only. Show
   an example from the largest angle shortfall.
4. Repeat at U = 2 and 5. At all three speeds compare range factors
   fixed at one and [.5,2], and compare 281 m for the main scenario.
   No significance tests or attribution of failures to a cause.

Replay `python3 -I experiments/lander-speed-angle/analysis.py`
with Python 3.12. Future checks could align the same detected
clicks with independent position and motion measurements.
