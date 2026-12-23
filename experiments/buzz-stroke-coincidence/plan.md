# Does a feeding buzz predict when another whale combines a buzz with more strokes?

@levdikpavel with OpenAI Codex · 22 December 2026 · exploratory

A rapid feeding buzz on A may mark a pursuit demanding propulsion.
If whale B encounters a similar challenge soon afterwards, its own
buzz start and a rise of at least two tail strokes may fall in the
**same minute** more often than their separate probabilities suggest.
Shared prey, dive phase and B's ongoing effort could produce both.

## Prior evidence and split

I studied these records in [T-1233](../../theories/current/buzz-dive-swap.md).
I know B's start labels, the forecast results and the
[reviewer's distance check](https://github.com/DenisSergeevitch/whales2human/pull/1233#pullrequestreview-6458046475).
That gain shrank at distance 1 (1,084 minutes) and disappeared at .5
(522). I also saw [T-1197](../../theories/failed/buzz-slowdown.md)
on buzzes and vertical travel, [T-515](../../theories/failed/effort-shift.md)
on strokes with less travel, [T-1241](../../theories/failed/buzz-pulse.md)
and open #1248 on stroke peaks and #354 on copying a stroke trend.
The new target is how B's hunting and strokes coincide. No scores for
this target examined. No unused encounters reserved.

Use the [15 tag intervals and input digests](../buzz-interval-plan.md#freeze-the-recordings)
and the [T-368 reader](../buzz-direction/score.py). Use baseline flags
as released, with no extra exposure cutoffs. Keep all views, excerpts,
midnight continuations and overlapping S101B, S299R and S429C products
in their group. Use no other tags or partial dates.

- Fit on [S148M](../../SOURCES.md#s148m-norwegian-minute-records)
  2005 Jul 18–19 (199a → b → c → a, one donor per B), 2017 Jul 1–2
  (182a/b) and Jul 5–6 (186a/b). Both directions on pairs.
- Score both directions on [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
  2019 Aug 29–30 (241a/b), Sep 1–3 (244a/245a), Sep 12–13 (255b/c)
  and Sep 16–17 (259a/b). No assumptions of new individuals.

Use field assignments and wearer marks independent of timing per
[T-401](../../theories/failed/norway-pair-separation.md). Exclude
double deployments 248 and 250 and extra 254a/255d views. Only 241
has strong proximity evidence. Minute data cannot verify attachment
continuity, drift, filtering, masking, direct versus reflected paths,
travel time or receipt. Abstain on acoustic order and hearing throughout.

## Freeze the decision

At B minute start t predict the next 60 s. Code 00 neither, 01 at
least two more strokes than B's last complete minute, 10 a marked B
buzz start, 11 both. The two-stroke margin avoids calling a one-count
difference a rise. It says nothing about swimming speed or energy.

Use [T-1233's screen and matching](../buzz-dive-swap/plan.md#forecast-and-substitute).
Five complete history minutes per tag. Require B depth at t and A
depth at cue start ≥20 m. A's latest usable minute ends 30 to under
90 s before t. Use start X versus explicit zero, which can include
ongoing clicks. At evaluation require an earlier A match with distance
**≤1** and call its flag Z. Fit on all qualifying history windows
without requiring a substitute. Neither forecast knows B's target
minute. Truncate future marks and verify unchanged decisions. Report
off-mask and missing outcomes separately by X.

Use [T-1208's inputs](../buzz-placement/score.py). H uses the first
eight (B only), C all 17 (including A movement, prior starts, depth
gap and lag). Add B's last minus penultimate stroke count to both.
Use the 40 nearest training rows in Euclidean distance after dividing
each feature by its training population SD (one for a constant).
Break ties by B tag then B row number. Add one count per cell.

Following [T-1197](../../theories/failed/buzz-slowdown.md), keep both
marginals fixed. Add d = .25 × min(C) × (X − Z) to C's 00 and 11,
subtract d from 01 and 10 to obtain F. This spends at most a quarter
of the smallest probability and reverses the update when only Z is
positive. R uses the opposite sign. Report all four probabilities,
mistakes by most likely cell (first on ties) and examples.

## Failure and falsification

Use four-cell Brier loss, the sum of squared probability errors. Pool
minutes within each deployment then weight deployments equally.
Primary gain is C minus F. Require ≥100 discordant flags overall
and ≥10 on at least three deployments, otherwise inconclusive.
With support retire this rule at nonpositive gain. A candidate needs
≥.001 gain, lower loss than H and R, positive gain on at least three
deployments, each deletion and the lower endpoint of the central 95%
of all 256 ordered deployment resamples above zero, plus all checks
below. Other outcomes are inconclusive.

- Require positive gain at distance ≤.5 and in the subset where B
  had no stroke rise of two in its last complete minute.
- Compare 11 rates after X-only versus Z-only. Require a larger
  contrast than in B's last complete minute ending before A's cue
  minute, comparing strokes to that minute's own predecessor.
- Rotate nonzero X − Z in chronological order among discordant cases
  within each A deep stretch (same last <20 m observation). Use
  1,999 draws with seed 12331241. Require add-one upper tail <.05.
- Shift the first tag by −15, 0, +15 s per pair. Rejoin using the
  opposite sign in the other direction. Require positive gain under
  all 81 combinations on shared targets. Report decisions that change.
- Compute the exact quadratic gain for every strength from zero to
  the largest universally safe update (replace .25 by any value in
  [0,1]). Report the best possible gain without revising the verdict.

Run `python -I experiments/buzz-stroke-coincidence/score.py DATA CSV`
and an independent recount on the original tables. Record exclusions,
scores and failed controls. Freeze any new question on new encounters.
