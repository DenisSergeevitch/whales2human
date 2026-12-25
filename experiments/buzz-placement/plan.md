# Can a feeding buzz locate the other whale's starts within a dive?

22 December 2026 · @SeiOkami with OpenAI Codex · exploratory

[T-547](../../theories/current/buzz-within.md) reported that adding
A's unexpected feeding buzz directly to B's history reduced mean log
loss from .474051 to .472404 in a post hoc test. It also split a
*different* association into within- and between-dive parts. I read
those outcomes, [T-368](../../theories/failed/buzz-direction.md),
[T-613](../../theories/failed/buzz-order.md) and the open
[#1180](https://github.com/DenisSergeevitch/whales2human/pull/1180),
including its pre-cue rates and clock reversal. That PR holds **A's**
five-minute count fixed. Here we hold **B's** total for each scored
stretch fixed to audit the original forecast's gain. The rival is
shared feeding activity that changes the expected number of marked
minutes in a dive without identifying their locations. I checked the
queue, input digests and code. No placement scores examined. All
recordings are spent, including the training data. No new reservation.

## Forecast before scoring

Reproduce [T-547's forecast](../buzz-within/plan.md#test-an-actual-forecast-too)
unchanged with its [reader](../buzz-direction/score.py) and
[fits](../buzz-within/score.py). Use the [15-view inventory, dates and
hashes](../buzz-interval-plan.md#freeze-the-recordings) for the same
two releases, with T-547's own masks and all ordered pairs. Train once
on Isojunno and teams' [S148M](../../SOURCES.md#s148m-norwegian-minute-records)
2005 Jul 18–19 (199a/b/c, all six directions, weight each B minute
once) and 2017 Jul 1–2 and 5–6 (182a/b and 186a/b). Use Session =
Baseline. Evaluate Wensveen et al.'s [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
on 2019 Aug 29–30 (241a/b), Sep 1–3 (244a/245a), Sep 12–13 (255b/c),
Sep 16–17 (259a/b), each in both directions. The fitBool_baseline
mask is retrospective and may include post-exposure intervals. Keep
overnight continuations, simultaneous sensors and reannotations (including
S101B and S299R) together. No partial dates. Exclude 254a, 255d,
same-whale pairs 248/250 and all unlisted tags.

At minute start t on B, forecast at least one marked feeding buzz start
in [t,t+60 s). Require first depth ≥20 m, five complete preceding baseline
minutes on B, and on A the last whole minute ending ≥30 s before t and
four preceding minutes. Require consecutive rows with depth, strokes
and observed start flags. Score only baseline targets with known flag.
A zero permits ongoing clicks. Report missing follow-up by A flag.
Use the authors' assigned wearers and starts, independent of this timing
test, via [#401](../../theories/failed/norway-pair-separation.md).
Only 241 has strong evidence for sustained proximity. Table times are
minute starts on 0.1 s grids. A common 2005 offset cancels. We cannot
check continuous attachment, sample rate or filtering delay, drift,
competitors, masking, copies, echoes, propagation or reception from
these tables. Abstain on direct arrivals and causal order throughout.

Keep B's depth, depth changes, strokes and prior marks (H). Context
(C) adds A's movement, earlier marks, depth gap and time lag. The
update adds log(1.5) × (X − q) to log odds, where X indicates a start
in A's latest eligible minute and q predicts X from context. Compare
the direct update D against H and the original context update F against
C. A start should shift weight toward that B minute.

## Test what part of the forecast worked

After issuing probabilities group consecutive **scored** minutes by
ordered pair, breaking at any gap. These are partial deep stretches.
For each model freeze its observed logits z and let k be the number
of B minutes with a start in a stretch. Score the observed set against
all subsets of size k, weighting each by exp(sum of its logits).
Placement loss is log of the sum of those weights minus the sum of
the observed positive logits. A constant shift cancels. All-zero and
all-one stretches contribute zero. Ordinary summed log loss minus
placement loss is the count component. This is an algebraic audit of
fixed forecasts. Later histories depend on earlier outcomes, so it
is not a generative probability for alternative whale sequences.
Neither k nor future coverage enters a prediction.

Primary saving = H minus D placement loss, summed per pair divided by
**all** scored minutes there, then averaged equally across four pairs.
Require ≥20 stretches containing both outcomes across ≥3 pairs or call
coverage inconclusive. Retire the timing prediction if mean saving ≤0
or fewer than three pairs gain. For a candidate require ≥.0008 nats
per minute (about half the published overall gain), positive savings
after every pair deletion, against context (C minus F), under both
clock stresses and over the reversed control below. Otherwise
inconclusive. Report central 95% of all 256 ordered pair resamples.
Do not give overlapping minutes independent votes for uncertainty.

- Reverse X within each stretch, keeping q and B fixed. This breaks
  alignment while preserving the count and run lengths up to reversal.
  Also split stretches at each change in B's previous start flag, and
  report the subset after two B zeros, retaining original stretch IDs
  while scoring only those rows. Compare pre-cue B starts (last complete
  minute before A's bin) by X. None of these rules establishes silence.
- Shift A ±15 s relative to B separately per direction, rebuild test
  windows and lag with training fixed. Count changed rows, cues and
  decisions at probability ≥.5. These are stresses, not error bounds.
- Verify that changing later marks leaves the forecast unchanged.
  Recount independently from source locators and check the split by a
  second calculation. Document exclusions, misses and changes. No
  optimization on these answers. Seek independent paired recordings
  with measured arrivals and prey next.

Run `python -I experiments/buzz-placement/score.py D D/placement.csv`
with the [two pinned files](../README.md#within-dive-buzz-timing).
Print scores and save all evaluation decisions and misses locally.
Freeze code before scoring. No source data in the branch.
