# Can faster clicks in the middle predict both outer tracks closing in?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

**Exploratory Listener test.** If search pace marks a more profitable
layer, then when the middle of three hunting tracks speeds up, do the
shallower and deeper tracks subsequently close the gap faster than
their depths, motions and own clicks predict? The two movements should
have opposite signs. Taking their difference cancels any common vertical
displacement. It cannot cancel separate returns to a preferred depth,
a moving prey boundary, missed clicks or errors in the depth estimates.

[The guide](../../theories/current/listener-summary.md),
[#1581](../../theories/failed/depth-direction.md) and
[#3328](../../theories/failed/depth-surprise.md) caution against a pace
effect. [#2576](../../theories/failed/depth-choice.md) and
[#3368](../../theories/current/pace-depth-choice.md) asked how a
single track should weight two neighbors. Here the change in the
middle track's pace must help predict **two** other movements in
specified directions. I have seen these results, earlier studies of
[shared depth](../../discoveries/shared-depth.md), the
[register](https://github.com/DenisSergeevitch/whales2human/issues/1062),
table headers, availability and checksums. No new triples, forecasts
or scores computed yet.

## Reused material and separation

Use the four Blake Escarpment deployments of
[@lemonleks's #2986](../../tools/whale-minutes.md) after @abarsegov,
at [88082edaa](https://github.com/DenisSergeevitch/whales2human/tree/88082edaae8bec698a3e16959898439d24224b44/experiments/whale-minutes).
Use days.csv (normalize CRLF to LF) and compressed recordings, whales
and minutes tables (unchanged bytes). The manifest will have SHA-256
`24c71f393fcaa7dbcb194f0b253cedf865a3e3c4a6e760820c4eb2c32dfc9d3e`
(days first, then whales, recordings, minutes, each in deployment order).
[University of New Hampshire, JASCO Applied Sciences, ADEON and NOAA NCEI](https://doi.org/10.25921/0ysj-0c90).
Day context via [Bruce Martin and Jennifer Miksis-Olds](https://doi.org/10.6084/m9.figshare.16595684.v2).
No audio or input records to be shared.

* Join every consecutive run of listed recording-start UTC days across
  all four instruments, including unscored days. Use BLE2017-501,
  BLE2018-508 and BLE2018-384 only on whole runs before the first
  listed BLE2019-705 day. Use BLE2019-705 only on whole runs after
  the last listed day of the earlier instruments. Quarantine the
  remainder. No fitting on test runs. All periods have been studied
  before. Runs are sampling units, without a guarantee of independent
  animals. Never join a track across recordings.
* Use a single episode per recording, with the first eligible pair
  of consecutive full minutes ending in m. Require one further full
  minute of scheduled recording. File fit ≥70, day kind other than
  'other' (unknown allowed), three tracks each with steady ≥60 and
  0.5 ≤ uneven <10. Also screen the long low-frequency candidate
  double clicks (track interval ≥1.4 s and low ≥0.9 where both given).
* In both minutes require all three depths, bearings, positive click
  intervals and pairwise circular bearing separations ≥20°. In m
  require three distinct depths. At the first eligible instant choose
  the triple maximizing the minimum of all six angular separations,
  breaking ties by smallest sorted numerical track indices. Label by
  depth at m only. Keep these roles even through crossings. No retries.
* Set the decision instant at the end of m, with the cue computed from
  m−1 and m. Score at m+1 only if both outer depths are observed.
  Report attrition. Never require the middle track to continue.
  Whole-track detection, fit and day filters can use later evidence.
  This is a retrospective prediction on catalogued tracks. We have
  neither the receivers' cue arrival times nor proof of hearing or
  sender identity. Time here is the recorder's one-minute grid.

## Locked comparison

Use metres positive downward. Let U be the shallow track, V the
deep one, M the middle. The two targets are U's depth change and
the negative of V's depth change. Their sum is **signed gap closure**.
Fix baseline predictions for each separately on complete training
episodes. Weight runs equally and recordings equally within each run.
Regress each movement on

* the three current depths, their squares and one-minute changes,
  both distances from the middle, the full gap and its square,
  and the products of each depth with its own change,
* the outer log click intervals and their one-minute changes, the
  previous middle log interval and the two current middle-to-outer
  circular bearing separations.

Use ridge regression with unpenalized intercept. Standardize each
column to weighted training mean zero and SD one (constant columns
to zero). Minimize weighted mean squared error plus 0.25 times
squared slope norm, no tuning. This allows both extremes to regress
independently toward hunting depths learned in the earlier period.
Show the baseline against simple persistence of depth, continuation
of the last change and a common return halfway to the mean current
training depth. Shared prey and nonlinear movement may remain.

Predict the middle log speedup z = log(previous interval / current
interval) from those same controls by the same training rule.
Use residual r = clip((z − predicted z) / log(1.2), −1, 1). Add
5r metres to **each inward** prediction. A residual 20% speed gain
forecasts 10 m of extra closure, with slowing giving the reverse.
This fixed challenge scale is a proposed forecast, with no fitted
effect size. Use the same predictions on all issued episodes.

## Decision, sensitivity and controls

Require ≥8 complete runs each in training and test. Require a ≥1%
reduction in test squared error on signed gap closure, a positive
reduction for each movement separately, positive closure gain after
dropping any one test run, and positive 2.5th percentile of mean
closure gain among 10,000 resamples of test runs with replacement
(NumPy default_rng seed 442008). Compare weighted mean losses, each
complete run receiving one vote split across its complete recordings.
Secondary controls diagnostic unless required below. If support fails call this inconclusive,
if support holds and the rule misses retire this adjustment.

* Repeat in reversed minute order (same day split, start at the
  other end, choose afresh, train anew). Require the forward closure
  gain in squared metres to exceed the reverse wherever both have
  ≥8 training and ≥8 test runs. A time-symmetric pattern may track
  the choice of extrema or the dive phase. Show gains without
  uncertain days and with only the first issued recording per run,
  holding the forward fits fixed. These subsets can be small.
* Test sensitivity by adding k times the proposed adjustment to
  **observed test targets**, k=1,2. Report the threshold k at
  which mean closure gain would change sign. Also find the smallest
  uniform bound on independent errors in observed endpoint depths
  that would suffice to erase its sign with forecasts fixed.
* For all issued forecasts, give each represented test run one
  vote split across its issued episodes. Find the attainable minimum
  and maximum average gain when each missing endpoint can take any
  depth in [0,1500] m (the depth search range in #2986). Retain
  every measured endpoint. No imputation from later rows. A claim
  on issued forecasts would require a positive lower bound.

If a split has no complete cases, report the exact obstruction.
Results cannot decide whether acceleration was heard, whether an
apparent change in click pace reflects missed detections, or whether
a shared prey layer attracts independent divers.
