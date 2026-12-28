# Can the gap between tracks rule out one returning whale?

27 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

Before scoring this check. The [stricter repeat of T-2097](../../discoveries/shared-hour.md#the-depth-forecast-again-by-a-stricter-rule)
by @abarsegov, its review, the [own-recorder correction](../own-recorder/README.md),
[#2968](../adeon/lander-moved.md), table headers and examples were known.
We reuse their recordings and ask about **exclusion**, with no new
animal identities, prediction date, listener or progress claim.
[Two pinned tables](inputs.sha256) from upstream `f3593cc741d624427769a9f2f5d539c6aba4f3fb`,
University of New Hampshire and JASCO Applied Sciences via NOAA NCEI
[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive).

[The published screen](../depth-ahead/ahead.py) compares the last to
first click gap with the distance between two [track summaries](../depth-ahead/whales.py).
Counterexample known before scoring. One animal moving directly away
at 2.2 m/s on a level path is heard uniformly on [0,230] and [290,520]
seconds. The median radii differ by 638 m. The gap is 60 s. Both
2.5 × 60 + 300 and 5 × 60 + 300 are below 638, even without error.
This is an example for the table rule, not a claim that the finder
must report this trajectory twice.

## Fixed comparison

Use the ten test deployments of [the plan](../depth-ahead/plan.md)
in `depth-ahead/whales.csv`. Exclude ble384 and ble705, which were
development. Check whether the same test rows are in the #2968 version
at `lander-moved/tables/whales.csv`, as multisets. If different, use
the former for reproduction and show both analyses separately.
Keep each row distinct. Use only complete rows with nonnegative
horizontal range, valid first ≤ last, finite depth, bearing and times.
Skip incomplete rows and report any. Join only within deployment using
the UTC file stamp plus the printed seconds. In the original comparison
keep ordered pairs at gap g in [60,2700) seconds and reported horizontal
distance d > 2.5g + 300 m. Reproduce the 3,081 pairs and 634 later
tracks before relying on a comparison. Stop on mismatch.

**Primary screen.** For each of those pairs use the following sufficient
condition for rejecting one continuous path. Assume one recorder frame,
a speed cap v = 2.5 m/s, straight sound at c = 1500 m/s, horizontal
ranges and bearings compatible with positions during the track, and
at most 300 m of combined additional error in the two summary
positions. This last number is the parent's allowance, not a measured
error bound. A separate sensitivity adds no such allowance. For the
tighter geometric formula below require the actual median radius to
be at least the lower bound used there. If that cannot be assumed,
use the universal bound instead.

- Use u = v/(1−v/c), allowing for a change in sound travel time under a
  3D speed cap. For each track let L = u(last − first + 1). The extra
  second allows rounding of both times. The file clock is taken as given.
- For reported median range r, let B = 2L. If r − 0.5 > L, replace B by
  L / cos(asin(L/(r − 0.5))/2). Under the assumptions this bounds the
  displacement from a track endpoint to the summary of median radius
  and circular mean direction. Add Q = 0.5 + 2r sin(0.025°) for printing
  to 1 m and 0.1°. Proof to accompany the score.
- Keep a pair if d > u(g + 1) + B₁ + B₂ + Q₁ + Q₂ + 300.
  Report retained pairs, later tracks, dates and exclusions, also
  splitting same vs different files and gaps below vs at least 12 minutes.
  Expect some published pairs to lose support. Failure to pass cannot
  show one animal or give an error rate.
- Compare the universal B = 2L, and the weaker-information radial rule
  |r₂ − r₁| > u(last₂ − first₁ + 1) + 301 using absolute times, alone.
  Repeat the primary screen varying one assumption at a time, v = 5,
  allowance 0 or 1,000 m, or u = v. Keep the original roster as the
  outer limit. Report the synthetic example and a pair that changes if
  one exists.

## Consequence for the depth comparison

Follow [the corrected score](../own-recorder/own_depth.py).
Within each deployment regress hunting depth by least squares on a
constant, range in km, its square, cosine and sine of bearing. Divide
residuals by their population SD. Fit on the complete test table
before restricting pairs. Report (1) all retained pairs, (2) removing
later rows of ble508 on 2018-09-10 and 11, (3) on the full retained set
first residualize the standardized values in each deployment on a
constant and sine and cosine of time of first click for 24 and 12 h
periods. Subtract each track's mean residual of other tracks within
700 m (strict) at least three UTC dates away in the same deployment.
Require three such tracks. Drop pairs lacking either adjusted depth.

For each comparison, each later track gives equal weight to all of
its eligible earlier partners, total one. With earlier and later values
x and y, divide weighted sum of xy by weighted sum of (x² + y²)/2.
As originally, resample whole later deployment-dates using the original
ordered list of contributing deployment-dates before any exclusions,
sorted by deployment then date. Issue 4,000 draws with replacement of
the same number of dates, NumPy default_rng(0).integers(0,n,(4000,n)).
Use linear 2.5 and 97.5 percentiles of defined draws and count failures.
Report the heaviest date and range omitting each date for the main
comparison. If more than 1% of draws are undefined or any required
estimate is missing, leave the comparison undecided. Ask whether the
three lower limits still exceed zero, without replacing the original
verdict. A reduced sample may lose power. This tests association
conditional on selected tracks, never proof of two animals, hearing,
independent encounters or a forecast available at the first click.
