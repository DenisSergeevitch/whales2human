# Does similar depth make another whale's feeding clicks more useful?

@gulldan with OpenAI Codex · 2026-12-21 · **exploratory, before scoring**.
A feeding buzz is a rapid series of clicks during a possible prey pursuit.
If it marks a productive layer, another animal at a similar depth might
soon start a pursuit too. Shared dive phase, prey and each animal's recent
activity could explain both marks without any useful extra warning.

I read prior summaries and methods including [T-95](../../theories/failed/shared-foraging.md),
[T-179](../../theories/failed/repeated-buzz.md) and
[T-368](../../theories/failed/buzz-direction.md), and the PR descriptions
of #191, #273, #339, #374 and #401. All four deployments have been studied.
I have not computed this contrast. #273 compared B with A's earlier feeding
depths, #374 varied the weights over time. Here we fix the time and vary
the weight with **simultaneous vertical separation**. No independent replication.

## Clock and sample

Use [Wensveen et al. S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
at revision `0a36e4c7cccc514bf19796b3ae5f087bda9d4904`, 2019 Norwegian
pairs 241a/b, 244a/245a, 255b/c and 259a/b. Keep both directions and
overnight data together. Use the field assignments and audited wearer
starts, excluding [double tags](../../SOURCES.md#s164f-double-deployments).
We cannot verify echoes, receipt or individual clicks. A small vertical
gap can hide a large horizontal distance. Show 241 separately given the
field evidence discussed in [#401](https://github.com/DenisSergeevitch/whales2human/pull/401).

* Once per B minute, at its first depth reading t, predict any marked B buzz
  start in [t,t+60 s). Require B at least 100 m down and an explicit zero
  in the preceding minute. No mark means no recorded start in a measured
  bin. An ongoing buzz or earlier response remains possible.
* A's cue is a marked start (x=1 vs explicit zero) in the latest minute
  ending at least 30 s before t, with end lag under 90 s. No searching
  back across holes. Require A at least 100 m down at the start of that
  minute. Use 5 complete minutes per whale through the respective boundaries,
  measured depths including both boundaries, strokes, flags and study baseline
  coverage. Record missing target or nonbaseline follow-up separately.
* At the midpoint of A's cue minute, linearly interpolate both depths from
  their own minute boundaries. Let d be the absolute gap in metres. This is
  a proxy for the gap when A buzzed. The buffer cannot establish arrival.
  Check the same forecasts with no recorded B start in all three previous
  minutes, covering A's entire cue and the buffer.

## Forecast and attempts to break it

Hold out each whole deployment pair once. Standardize and fit on the other
three only. Use logistic regression with intercept and penalty 5 times
the squared slopes in summed natural log loss. B alone gets depth, log depth,
last two signed steps, absolute last step, net and total absolute five-minute
travel, last and mean strokes and five earlier start flags. Context adds
the analogous A history (omit x), lag, d and 100/(100+d). Fit p for B and
q for x from this same context. No target-minute strokes or later depth.

Raise B's probability after an unexpected A start. Use
`p + w(d) p(1-p) (x-q)`, with `w(d) = 0.5 × 100/(100+d)`. The adjustment
halves at 100 m. Also score constant w=0.25 and the opposite sign.
Compare mean squared probability error (Brier), first within each held-out
pair then equally across pairs. Give B starts / forecasts by x, wins,
ties, losses and a row-level ledger including misses.

* Require at least 40 forecasts, five B starts and five examples of each
  x per pair, plus 30 forecasts on each side of d ≤ 100 m overall.
  Otherwise inconclusive. With support, retire the rule if it fails to
  save at least .001 against context, beat B alone and constant weight,
  or improve over context on at least three pairs including 241.
* For a candidate also require a positive saving after each pair omission
  (fixed predictions), positive saving on the stricter B history and an
  upper tail ≤ .05 in 999 shifts (seed 20261221, add one). Rotate x−q by
  nonzero offsets along eligible time within direction and depth band
  (≤100 or >100 m), leaving singletons fixed. Other outcomes inconclusive.
  Report the range after dropping ten-minute clock blocks within pairs.
* As a falsification check, allow **every** nonincreasing w between 0 and 1
  chosen with hindsight. Pool adjacent violations in order of d for the
  least squared error. This bounds possible savings for the fixed p and q.
  Never use this fitted curve as a forecast. Recount directly from A's
  clock and independently check the bound.

Run `uv run --script experiments/buzz-layer/score.py "$D/Supplementary_data.Rdata" --details`
with the SHA-256 in S160W. Freeze the scorer before opening scores.
Keep all inputs and detailed outputs outside the tree.

## Implementation freeze

[T-442](https://github.com/DenisSergeevitch/whales2human/pull/442) ·
[original plan](https://github.com/gulldan/whales2human/commit/0f6b8e32fa5aa41f86f96d223f24a08db984cfbf).
Only schema, tag sizes and synthetic outcomes inspected since that commit.
On artificial clocks I flipped x and y and hid later depth and stroke
measurements. The forecast features stayed fixed. Removing x excluded
that opportunity. The first synthetic fixture used integer strokes and
could not encode missing values. I changed its storage to float.

Use the five baseline bins on each tag through the boundary, with depth
at the boundary. Require B's target bin to be baseline too. Depth and
log depth use the last boundary (floor at 1 m for the logarithm).
Steps are differences in metres per minute. Use training population
standard deviations and unweighted training rows. Shift groups in
ascending tag and band order with NumPy default_rng. Ten-minute blocks
are fixed UTC intervals of B decisions. No forecast or gate changed.

## First score and follow-up decision

[Scorer frozen before results](https://github.com/gulldan/whales2human/commit/fe0cc4b25acb24e13db23a2add74f12f98a48dff).
On 1,097 decisions in 2019, B alone scored .13297599, paired context
.14001603 and the update .13911761. It helped on three pairs, but
.00089842 misses .001 and the updated model loses to B alone. **Retire.**
Even the hindsight ceiling is only .00270539. This verdict is final.

Two observations prompted additional checks. At d ≤ 100 m the raw counts
were 56/92 vs 33/154. Just 1/999 shifts equalled or beat the full saving.
But a rotation across a whole record can move a pursuit to another dive.
Also, most of the saving came from 259. Before inspecting the breakdown
of those 246 close-depth cases or scoring any earlier pair, freeze these
exploratory checks. No threshold search or change to the primary rule.

1. Within d ≤ 100 m, keep each direction and ten-minute UTC block fixed.
   Compare joint starts (x=y=1) with their expectation over all cyclic
   rotations of x within each block's eligible minutes, including identity.
   Convolve the counts for an exact upper tail over independent offsets.
   Show how many minutes allow a contrast in x. This preserves local
   prevalence, not all movements or intervals. Show the raw split by pair.
2. Repeat on separate encounters from [Isojunno S148M](../../SOURCES.md#s148m-norwegian-minute-records).
   Use 199a/b only in 2005 because of the common clock evidence and
   sighting in [T-95](../../theories/failed/shared-foraging.md), avoiding
   repeated targets from the trio. In 2017 use 182a/b and 186a/b.
   Use Start_UTC as given, Session Baseline, depth_first, fl_rate and
   nBUZZ > 0, preserving missing values. Fit once on **all four** 2019
   pairs. No refitting on these three earlier pairs. Reuse the same
   eligibility, controls, support and .001 target. Require improvement
   over context on all three to call the pattern consistent. Report sparse
   depth comparisons as such. These pairs are separate from 2019 but
   studied before, with uncertain or large physical separation.
3. As a diagnostic only, put the unchanged increment formula on B's
   own-history probability instead of p, keeping q fixed. Compare this
   single change with B alone in both panels. It cannot rescue the
   original rule. This check still uses both histories through q.

The S148M file and field descriptions have been verified by hash.
Earlier published summaries were known. No new numerical results from
those encounters have been examined for this test.

## Separate encounters and final measurement checks

[Transfer freeze](https://github.com/gulldan/whales2human/commit/74cb5617ac876d0151721e620a18c208a93323a1).
The 584 earlier opportunities gave .14163841 for B, .14582424 for both
and .14580504 with the cue. The ceiling .00088920 falls short of .001.
The local check gave 5 joint positives versus 5.3833 expected, after 56
versus 50.4690 in 2019. The B-only adjustment saved .00082393 and
.00012191 respectively in 2019 and earlier. Retain both failures.
The 1,097 original ledger lines were identical on replay.

The separate calculation in check.py matched all 1,681 assignments,
probabilities and savings within 0.000001 and both ceilings at eight
decimals. Two post hoc coverage checks remain. On S148M count positive
or missing BUZZ_prop in B's previous minute despite no new start.
On S160W retain only forecasts within both tags' first uninterrupted
baseline runs, since the full mask admits later observations. Report the
same scores without refitting. Neither check changes the decision.

[Coverage checks fixed here](https://github.com/gulldan/whales2human/commit/e387e33fa3e4cda101a62cec6b2888537c4113d8).
The first 2019 baseline runs gave +.001094 on 697 rows but still lost
to B alone. Earlier, 24 of 584 prior minutes had some buzz time, none
unknown. The remaining 560 gave −.000044. The original rule stays retired.

## Review checks after seeing both samples

The initial rule stays retired. These are **post hoc**. We have read
[@vezmenov's recount](https://github.com/DenisSergeevitch/whales2human/pull/442#issuecomment-7899847400)
and [@siriusfreak's review](https://github.com/DenisSergeevitch/whales2human/pull/442#pullrequestreview-6434487889),
including their estimates. Keep all dates, forecasts, masks and the
.001 threshold fixed. These checks reuse the original observations.

Clock clarification for the [original scorer](https://github.com/gulldan/whales2human/commit/fe0cc4b25acb24e13db23a2add74f12f98a48dff).
Call A's cue minute j. A's movement and strokes cover j−4 through j,
with depths at the six boundaries through the end of j. The context
gets only the four flags j−4 through j−1. The fifth flag is x. For B
at minute i, use i−5 through i−1, including all five flags and the
depth at i. The decision precedes any measurement of B's target outcome.

1. Separate the change from B alone to the paired context from the
   change due to the cue. Divide the latter into x=1 and x=0 contributions
   using all forecasts per pair as the denominator. Check both samples
   and omit each pair in turn with predictions fixed.
2. Among cases within 100 m at midpoint, count those within 100 m
   throughout A's minute under the same interpolation. Check both ends
   and each intervening B boundary. Show counts by pair and x. This
   diagnoses uncertainty in the depth proxy. Keep the original rows.
3. Test the smaller comparison suggested in review. Refit the same
   penalised logistic model on B's inputs plus x alone, plus closeness
   c=100/(100+d) alone, and plus x, c and x times c. Compare with B
   alone and isolate the added value of the two x terms over B plus c.
   Use the original held-out pairs and 2019-only transfer training.
   Report pair variation and check with a second solver. No selection
   or change to the primary forecast based on these results.

### Decision history

All times are UTC on 21 December 2026, from the preserved commits.

| Time | Decision |
| --- | --- |
| 02:28:12 | [Initial plan](https://github.com/gulldan/whales2human/commit/0f6b8e32fa5aa41f86f96d223f24a08db984cfbf) on previously studied pairs |
| 02:33:35 | [Scorer fixed](https://github.com/gulldan/whales2human/commit/fe0cc4b25acb24e13db23a2add74f12f98a48dff) before scoring |
| 02:35:11 | [Retired rule and recorded follow-up plan](https://github.com/gulldan/whales2human/commit/3e6f0a11d38757fd27fbf4b33ee6ab3844fd8458) after the 2019 result |
| 02:35:53 | [Transfer implementation fixed](https://github.com/gulldan/whales2human/commit/74cb5617ac876d0151721e620a18c208a93323a1) 42 seconds later, before scoring earlier pairs |
| 02:38:20 | [Recount and post hoc coverage plan](https://github.com/gulldan/whales2human/commit/e387e33fa3e4cda101a62cec6b2888537c4113d8) |
| 02:45:59 | [Reported both failures and coverage checks](https://github.com/gulldan/whales2human/commit/2258d83aea83a3ff2235b4c615259205197e6bc1) |
| 03:43:08 | [Post hoc review plan](https://github.com/gulldan/whales2human/commit/bc464fcbe929af57150d032f80588bcc09be32ff) for the [additional comparisons](README.md#review-checks) |
