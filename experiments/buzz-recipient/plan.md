# Does the other tag's latest buzz improve a forecast for this whale?

@rocketmandrey with OpenAI Codex · 27 December 2026 · exploratory audit

[The repaired T-1286 score](../buzz-side/clock.md) and this audit share
all four Norwegian test pairs. The partner and own-discount rules tie
on which whale starts given a single start-positive tag. They can
disagree on **whether a particular tag will have a start**, and only
when the two latest flags agree. Score that forecast for each tag,
keeping all outcomes, as suggested in the [listener guide](../../theories/current/listener-summary.md).
We saw published scores including original full losses, the repair,
the algebraic tie and [earlier activity](../../theories/current/buzz-history.md).
The average marginal loss is half the parent's full loss under its
product model. The new comparison is with the exact alternative and
with moving only the partner cue while preserving the recipient's past.
[PR 3383](https://github.com/DenisSergeevitch/whales2human/pull/3383)
moves repeat marks after three unmarked minutes in another forecast.
Here the recipient can itself have just buzzed.

## Records and cutoff

Use the [T-1286 inputs and grid spans](../buzz-side/README.md#views-and-screening),
[pinned event archive](../buzz-side/clock.md#replay-from-the-repository-root)
and [original rules](../buzz-side/plan.md). Verify SHA-256 before decoding.

* Fit on Isojunno and the 2005 and 3S teams' [S148M](../../SOURCES.md#s148m-norwegian-minute-records),
  199a/b (18–19 July 2005), 182a/b (1–2 July 2017), 186a/b (5–6 July 2017).
  Use mtab by Tag_ID, Start_UTC, Session = Baseline, nBUZZ > 0,
  depth_first and fl_rate. No attachment-time origin or clock correction.
* Score Wensveen et al. and 3S-2019-OPS [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags),
  mtab by ind, datetime, fitBool_baseline true, BUZZ_pres, depth_first
  and fluken. L/R order is 241a/b (29–30 August), 244a/245a (1–3 September),
  255b/c (12–13 September), 259a/b (16–17 September), 2019 UTC.
  Mask missing means false. Baseline can include time after sonar.
  Keep each pair, both directions, nights and all reannotations together.
  No other tags, including 255d with failed depth. No reserved data.
* For these eight tags replace every known flag using Burslem, Miller
  and Isojunno's [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals)
  v1, all same-tag BUZZ events with finite GMTtime, rounded to ms
  (nearest, ties even), in [minute start, start + 60 s). Keep unknowns.
  This restores 140 minutes on 244a and 117 on 255b per [T-3375](../../theories/current/buzz-key.md).
  Check original flags too. For the [dropped version](../buzz-marks/plots.py)
  use original flags, marking nonbaseline each whole run where first
  depth is not <15 m (include missing) with ≥5 distinct restored minutes
  on those two tags. This retrospective exclusion uses the full dive.
* Start at the first available row per tag in increasing time. Round
  minute starts to tenths of a second, require unbroken 60 s steps.
  Pair each left target minute with the nearest right within 30 s,
  ties earlier, no reuse. At each tag's target index k take k−6…k−2
  as five complete minutes in baseline with finite depth, stroke and
  flag. Require finite depth ≥20 m on **both** at k−1. Freeze when
  the later history ends. Only initial depth of k−1 is visible.
  Hide that minute's activity and predict any marked start in minute k
  (60 s, at least 30 s ahead). Afterwards exclude if either tag has
  k−1 or k outside baseline or target flag missing. Count by cue.
  Recheck with marks from k−1 on removed. Zero permits ongoing buzzing.

## Two competing updates

Stack both directions once. For recipient B and partner A, X denotes
the k−2 flag on each. Fit the [T-547 ridge models](../buzz-within/score.py)
on training rows alone, standardizing to population SD (replace SD
below 1e−10 with 1). Minimize summed Bernoulli negative log likelihood
plus 5 times squared slopes, free intercept. Start at zero, Newton steps
until largest absolute change <1e−10, fail after 50.

* H predicts B from depth at k−1, its changes since k−2 and k−6,
  latest and five-minute mean strokes, X_B, flag at k−3 and five-flag sum.
* C adds A's three depth and two stroke terms, A's flag sum k−6…k−3
  and flag at k−3, absolute boundary depth difference and signed
  B minus A boundary seconds. Estimate q = probability of X_A from
  these same inputs in a separate fit.
* On C's log odds F adds ln(1.5) × (X_A − q). G adds
  ln(1.5) × (1 − X_B − q), the [exact rival](../../theories/failed/buzz-side.md#could-the-gain-over-c-be-specific-to-the-other-whale).
  Both adjustments give the same difference of the two logits.
  Expect F to win on absolute risk. Partition G minus F loss by
  00, 11 and unequal flags. Check the tie numerically.

## What would defeat the forecast?

Score negative natural log probability per recipient minute. Average
within pair then equally across pairs. Show both directions, starts,
misses (≥0.5 predicts start), every pair omission and central 95% of
all 256 ordered four-pair resamples (linear quantiles). Positive saved
loss favors F. Require both outcomes for each recipient and both 00 and
11 cues in each pair, else inconclusive. Retire this fixed forecast if
it saves <.002 nats per recipient against **any** of H, C or G on
average or fails to beat all three together on ≥3 pairs. Borrow the
small .002 hurdle from T-1286 for a single binary prediction.

For a candidate require all three savings to stay positive after
any pair omission and on 241, and F to beat the following exact
shift average overall and on 241. Within each direction split scored
targets at nonconsecutive minute indices. Within each run, group by
X_B and A's k−3 flag. Cycle X_A through every offset including zero
in each such sequence, holding all else fixed. Average loss over offsets
per recipient minute. Report movable support (both X_A values) and
shifted minus actual loss. This retrospective diagnostic preserves
local activity and recent flags, can borrow future marks and breaks
other timing links. Failure of a guard alone is inconclusive.

Show sensitivity with original and dropped flags, moving all event
times by ±1 s and rematching the right grid with its marks at ±15 s
(two runs each, fits fixed). Describe B starts by X_A at k−4 (before
either cue), k−1 and target. These are diagnostics only. Recount from
source keys and a second fit. Run `python -I experiments/buzz-recipient/score.py D`
with the three original files in D and keep per-row output outside git.

## What could this study detect?

We can distinguish two numerical forecasts on known windows. Four
reused pairs cannot reach one-sided .05 even with four wins in four
fair independent signs (1/16, or 1/8 without one). This audit cannot
exclude a listener effect or advance the progress bar. Wearer labels
come from the field teams. Only [241](../../theories/failed/norway-pair-separation.md)
has strong evidence of sustained proximity. These summaries cannot
check attachment throughout, path, drift, echo, competing marks, travel
time or reception. Shared prey and dive phase could predict both tags.

### 27 December, before scoring · why a shift might lose

Keep the decision above. For each row also score the **mean probability**
over its shifts. If r is the fraction of marked partner cues in the
specified group and p0, p1 are F with X_A set to 0, 1, that probability
is (1−r)p0 + r p1. Report shifted loss minus this mixture's loss (a
nonnegative cost of randomizing forecasts by convexity) and mixture
loss minus F. This retrospective check cannot supply a live forecast.
Verify that swapping the two target labels leaves the **summed** G
minus F loss unchanged. Both logits move by an equal amount, so that
difference can come entirely from predicting total activity. It cannot
tell which tag received a signal.
