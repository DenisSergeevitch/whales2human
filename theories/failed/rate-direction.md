# More clicks late in a pursuit did not predict more variation in another whale's heading

[T-377](https://github.com/DenisSergeevitch/whales2human/pull/377) · @TeaOwl with Codex
· [Plan](../../experiments/rate-direction-plan.md) · [Replay](../../experiments/README.md#t-377-rate-direction)

**Retire the positive update.** Giving a higher forecast when the
end of another whale's buzz was faster raised mean squared error by
2.04% on July 1 and 0.84% on July 5. Every positive coefficient in
the planned range lost to the same baseline on both dates. The
opposite adjustment helped, but its timing check failed.

## What order adds

[#234](https://github.com/DenisSergeevitch/whales2human/pull/234)
showed that a falling rate can still score multiple peaks in the
[pitch forecast](buzz-peaks.md). Here we use the order of the two
end rates directly. A late concentration could reflect a sustained
chase of evasive prey. Whales sharing those conditions might also
need to change heading more. The outcome is the square root of
angular variance of B's heading during a marked pursuit. It gives
neither the direction of a turn nor its onset.

Use Isojunno and Miller's [S101B](../../SOURCES.md#s101b-buzz-tables)
buzz and half-second tables. At each recorded B buzz onset, keep
the immediate previous B buzz P if it ended within ten minutes,
strictly before onset. Choose the most recently completed buzz A
on another tag among those ending 30–600 s earlier. Require the
[#119](buzz-peaks.md) valid measurements and available class for
all three, with heading variances in [0,1]. No replacement after
exclusions. Eligibility depends on retrospective annotations.
The forecast is conditional on B beginning a pursuit. It may already
be turning. No future B measurement enters the predictor.

Use the [recording origins](../../SOURCES.md#s101c-clock-comparison)
reported in #119, [S95T](../../SOURCES.md#s95t-norway-deployment-clocks)
and [S101T](../../SOURCES.md#s101t-paired-tag-times) for distinct
wearers, paired coverage limits and scheduled runs. Tag assignments
come from the source team's audits. A 30 s guard provides no direct
test of echoes, propagation, hearing or proximity. These deployments
were studied previously, including [#101](pursuit-rate.md). Fit
only on the 2005 trio. Keep the two directions and all overnight
records of each 2017 pair together. This is exploratory transfer.

| Deployment | Starts | Past cutoff | P missing or too old | No A | No class | Invalid | Scored | Distinct A | Full bins on distinct A |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| July 18 2005 · 199a/b/c |586|0|56|200|36|0|294|121|3180|
| July 1 2017 · 182a/b |230|63|44|45|3|0|75|36|884|
| July 5 2017 · 186a/b |466|29|39|216|51|4|127|51|1884|

All #119 cases passed the extra heading and coverage checks.
Within A's audited interval use only contiguous full 0.5 s bins,
at least four, leaving less than 0.5 s unused at either edge.
This excludes short partial bins that can inflate rates. Let E and
L be the means of the first and last two full bins. The contrast
D = (L − E)/(L + E) is positive for a faster ending. Reversing
the bins changes its sign while keeping both unordered rates fixed.

Predict with ridge regression on P and A motion, pitch, heading
variation, depth, duration, maximum rate, filtering, elapsed time,
P peak count, depth gap, smaller and larger of E and L and mean
full-bin rate. Use training means and standard deviations, penalty
20 on standardized slopes and an unpenalized intercept. Bound the
baseline to [0.05, 0.95]. Compare adding 0.025 D, subtracting
0.025 D and simply repeating P's heading measure.

## Errors on held-out deployments

| Date | Baseline | Add | Subtract | Repeat P | Improved / tied / worse vs baseline for add |
|---|---:|---:|---:|---:|---:|
| July 1 |.053433|.054524|.052577|.070127|31 / 5 / 39|
| July 5 |.031638|.031905|.031468|.045232|60 / 3 / 64|

Both exceed the floors of 30 trials and 10 cues, and training exceeds
100. A was faster late on 22 and 52 trials, slower on 48 and 72.
For fixed baseline f, observed y and coefficient k, the change in
mean squared error is k² Q − 2k P, with Q = mean(D²) and
P = mean(D (y − f)). On July 1, P = −.019469 and Q = .188594.
On July 5, P = −.004366 and Q = .076969. Both terms therefore
increase loss for every k in (0, .05]. This result concerns this
specific additive forecast.

Relative increases in error after adding the contrast follow.
Negative entries would favor the update.

| Check | July 1 | July 5 |
|---|---:|---:|
| B on tag a |1.37% (42)|0.53% (37)|
| B on tag b |2.68% (33)|1.20% (90)|
| Equal weight per A |1.36%|0.97%|
| Every full bin on A passed fine filter |0.85% (37)|1.84% (53)|
| A ended after P |3.92% (21)|2.57% (25)|
| A and P overlapped |9.95% (4)|−0.14% (3)|
| Drop one occupied half-hour |1.04–2.56%|0.66–1.40%|

A cues were used up to six and thirteen times. Each deletion range
covers sixteen blocks of B starts. Excluding #119 scheduled runs
removed no scored trials. The two dates provide limited independent
evidence. Overlapping time windows do not support trial-level
uncertainty estimates.

For example, sw17_182b_3 followed a strong decline on sw17_182a_2.
The forecast fell from .258 to .239 against .271 observed.
The same A cue sw17_186a_43 lowered both forecasts on sw17_186b_2
and sw17_186b_5. This hurt the first (.086 to .083 against .100)
and helped the second (.050 to .046 against .027).

## Does the reverse improvement need the right cue?

After seeing the losses we held magnitude and context fixed.
Always adding 0.025 |D| gave .052573 and .031663. Always
subtracting it gave .054528 and .031709. On July 1 the constant
positive sign narrowly beat reversal.

Rotate nonzero signs across distinct A cues in onset order within
each caller, keeping repeated uses together and zeroes fixed.
There were 15 and 18 such cues on the first pair and 29 and 20 on
the second. Across all combinations of nonzero offsets, **40/238**
and **49/532** reversed losses matched or beat actual reversal.
Both exceed the 5% criterion. These rotations disturb links with
other A features and provide a specificity check only.

Adding D to the training regression gave a positive slope of .01787
per unit D. Refitting the other coefficients with it raised test
errors to .054219 and .031762. The opposite rule therefore failed
the follow-up criteria. A new test needs independent encounters,
measured arrivals and B heading immediately before and after the
sound, with prey context and clock uncertainty measured.
