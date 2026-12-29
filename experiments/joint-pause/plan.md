# Will one tag resume search sooner while both lists are quiet?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

## What is new

Suppose B has paused during an extended spell of regular search clicks.
Does the chance of B resuming rise if regular clicks have also fallen
away on A? Complementary search predicts an increase. Shared prey
conditions, a common stage in the dive or correlated missed detections
could instead produce two long gaps together.

On the same eight spent tag dates,
[@lazarevtill in #429](../../theories/failed/next-click.md)
tested whether B **starts** a pause after A, and
[#2679](../../theories/failed/s429c-paired-pause-synchrony.md)
tested the next half-minute of pause burden.
[#1804](../../theories/failed/social-brake.md) used the late-click
warning in [#1767](../../theories/current/late-click.md).
[#2230](../../theories/failed/restart-pace.md) scored the pace after
the gap. [#3716](../../theories/failed/search-after-chase.md) applied
a pace adjustment after a marked feeding buzz in other data.
Here, once the listener's gap has already lasted a fixed time, does a
joint gap predict a quicker return than its own history suggests?
The observation that distinguishes the forecasts is a return within
three seconds on this **conditional** clock.

Exploratory. I know these results, the shared-click failures and
clock corrections, [#4053](https://github.com/DenisSergeevitch/whales2human/pull/4053)
on matching elapsed pauses, and a local analysis of the effect of
counting continuations there. I have not counted this sample or
scored these forecasts. See the [movement and hunting guide](../../theories/current/listener-summary.md).
This can settle the fate of a timing forecast on the published lists.
There is no plan to infer the absence of a biological response, estimate
its prevalence, reserve a batch or change the progress bar.

## Input and unit

Use the local [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
`clall.txt` of Marques and the original tag teams. Require SHA-256
`266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`.
No redistribution. Read the ordered EXACT mapping as literals, without
executing [#429's program](../next_click.py), SHA-256
`d2da983c70e441029dc44471fbaa7e294741679bddf6a72fcdc3ab345c698b42`
after converting CRLF to LF. For each of its eight distinct dates use
the first pair in declaration order. Thus on the four-tag day use
only the first two tags, excluding the tag with a sampling break
and all pairs with unresolved shifts. Add the listed offset to every
time on the second list. No other column or sensor stream supplies
the clock. For every deployment take seconds and depth from columns
2 and 4 after the row number in column 1, with tag in column 3.
Round times to nearest microsecond, ties to even. Sort per tag, keep
the first listed depth at coincident times and count ties.

Use both directed choices of B within each pair. Weight each held
group equally, pooling directions within group. Group dates by
deployment year and day of year, joining consecutive dates, so no
overnight exchange changes fold. All views and known analyses of
these dates count as reuse. Also report the full analysis without
the sonar-exposure date (seventh in first-appearance order, the
only date in 2019). That date also contains a list flagged for
missing buzzes. No unrelated namesake lists enter. Read the
[fault ledger](../../tools/known-faults.md) and
[coverage audit](../buzz-marks/README.md#the-click-lists-of-s429c).
There is no complete validation of these paired lists for buzzes.
We predict **listed ordinary clicks**, with no classification of
a chase or feeding by absence.

## Clock, opportunities and outcomes

Use raw marks sorted on each list. An ordinary mark has both adjacent
raw gaps strictly greater than 0.25 seconds, treating an absent
neighbour as infinitely distant. Its time becomes usable exactly
0.25 s after the mark. Thus only marks through s−0.25 can be
classified at time s. This waiting rule makes the use of following
gaps explicit. A rapid burst may leave a gap in ordinary clicks.
The same selection applies to every list. All window ends below
include their right boundary and exclude their left boundary.

1. Issue at t = u+3.25 seconds for each ordinary B mark u if no
   ordinary mark follows through t−0.25, and no raw B mark lies in
   (t−0.25,t]. This excludes a return already under way at the
   decision. Require B's last six ordinary marks through u to have
   five gaps no greater than 2.5 s. Require both lists to extend
   from at least t−65 through at least t+8 by their first and last
   raw marks. Treat this last condition as retrospective coverage
   selection. Report the count failing each screen.
2. Set the A clock cutoff s=t−0.7, using the nominal delay of
   [#429](../next_click.py). Write a=s−0.25−3. Require at least
   20 ordinary B marks in (u−60,u] and 20 ordinary A marks in
   (a−60,a]. Each list must have at least four of these marks in
   its last ten seconds and its most recent mark there must have
   finite depth at least 100 m. Reject nonfinite depths in either
   60 s history. Thus relative inactivity at the start of the minute
   does not qualify as a joint gap without recent A activity.
3. Protect against one train on both lists. Flag a shared stretch
   if five consecutive ordinary marks on each list begin less than
   2.5 s apart and the four corresponding gaps differ by strictly
   less than 2 ms each, searching every pair of starts. On both
   lists require the final mark to be confirmed through s.
   Reject when either final mark is later than t−60. This uses
   only available evidence. A separate retrospective screen removes
   any decision within 30 s inclusive of **any** of the ten marks
   in any such match, allowing later marks to finish a match. See
   [#1338](../../theories/current/click-maker.md).
4. Sort survivors by t, first-listed tag as B first on ties.
   Keep the earliest per date, then the earliest at least 12 s
   after the latest kept, across both directions. This keeps the
   gap, primary endpoint, verification of return and lead control
   from occupying the same period twice. Histories can overlap.
   Repeat with 75 s spacing so even histories stay apart.
5. Exposure C means no confirmed ordinary A mark in (a,a+3].
   The forecast is earlier than the first possible **new** B
   mark in its target. Y equals one if an ordinary B mark occurs
   in (t,t+3]. Report the first such wait capped at 3 s. Retain
   zeros. Repeat scoring for any raw B mark in that window,
   and separately require that the first returning ordinary mark
   be followed by two ordinary gaps at most 1.5 s each. Missing
   confirmation counts against this last endpoint. Report who
   returns first for the joint-gap windows as a descriptive audit
   only. Compare the next ordinary marks of both tags on the
   common clock in (t,t+3], keeping neither and ties separate.

The tag clocks give no verified arrival at B. Relative clock drift,
unknown range, echoes, clicks assigned to both animals, missing weak
clicks and sensor coverage remain unresolved. One common delay
cannot describe every transmission. Repeat the entire analysis at
delays 0 and 1.4 seconds, moving both the A history and cue. Make
no assertion of response order or of continued silence between
marks. A correction that requires an unmeasured direct path will
remain a proposal.

## The forecast to beat

For each listener use a binary logistic regression fit only on other
groups. For **each** of the two 60 s histories ending u and a above
compute the counts of ordinary marks in the last 10, 30 and 60 s,
the number of gaps above 2.5 s between marks in the 60 s window,
median and maximum internal gap, median of the last three gaps,
latest depth, difference between last and first depths, age of
latest mark at the history end and count in the final run (after
the last internal gap above 2.5 s or the whole window).
For B add log of the latest gap over the median of the four gaps
before it, its square, and the number of raw B marks in (u,t].
Add absolute difference between the two latest depths. Counts
and depth trends allow common activity and individual pace.
These controls cannot measure prey directly.

Standardise columns to training mean and population SD with constant
columns set to zero. Minimise summed natural-log loss plus twice
the squared Euclidean norm of the slopes. Free intercept. If the
training outcome is constant, use (positives+1)/(n+2), including
an empty fold. Clip reference probabilities to [0.01,0.99].
For C=1 multiply this probability's **odds** by 1.5. Change
nothing when C=0. As the opposite forecast divide by 1.5 instead.
This changes a 50% chance of return to 60% or 40%, a useful contrast
relative to a three-second horizon.

Score reference minus proposed **mean squared probability error**
(Brier loss), averaging first per held group and then equally.
Count all retained opportunities, no updates included. Also report
the analogous gain on C windows with equal weight on represented
groups. Give observed and predicted counts, error contributions,
group omissions with held fits fixed and a descriptive 95% range
by resampling group means 10,000 times with NumPy default_rng
seed 4093. A null result limits this rule on the recorded clocks.

## Can an unrelated gap do as well?

* Keep predictions and opportunities fixed. Apply the multiplier
  instead on absence of ordinary A marks in (t+3.5,t+6.5].
  This whole window begins after the primary return and its
  confirmation. Also move the real trigger window 15 seconds earlier.
  Report window counts. These controls can reflect shared timing.
* For a frequency-matched placebo, within each date and direction
  rotate the vector of C flags over retained opportunities by every
  possible cyclic shift, including zero and fixed singletons.
  Compute the exact mean placebo gain by averaging independently
  within each stratum. This is a descriptive counterfactual, with
  no claim of exchangeable phases. Identify how many flags can move.
* Without refitting the baseline, ask whether even a better fixed
  multiplier on the same side could matter. For every C window a
  larger multiplier increases its forecast. In the compact coordinate
  v=f/(1+f), cover 1.0≤f≤infinity on 2,048 equal subintervals of
  [0.5,1]. Bound each success by its more favourable right endpoint
  and each loss by its left endpoint. Report an achievable score
  at a grid point and this upper bound. This uses hindsight.

Require at least five groups with both C states, 60 joint gaps,
100 controls, and at least 15 successes and 15 misses in joint
gaps. Below this report insufficient support. A candidate needs
gain ≥0.001, positive with each group omitted, better than the
opposite, future, stale and mean rotated rules. Require positive
gain also for the confirmed train, both alternate delays, the
retrospective duplicate screen and omission of 2019, with some
joint gaps for each. Otherwise retire this proposed update or
declare the required check unavailable. Long spacing and raw marks
are diagnostic only. Do not treat either result as a test of
what a whale heard.

Run `python3 -IB experiments/joint-pause/score.py CLALL_TXT`
with Python, NumPy and SciPy. Start with a synthetic check that the
multiplier helps for a true rise from .5 to .6 but hurts without
the rise. Test censoring, simultaneous decisions, delayed click
classification and the cutoff by changing later rows. Independently
reconstruct the primary sample and verify the gain. Preserve
failures, assumptions and all changes after the plan.
