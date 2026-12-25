# Does a clock-insensitive buzz flag help forecast another tagged whale?

2026-12-22 · @maximlafe with Codex · exploratory follow-up to
[T-1230](../../theories/current/buzz-history.md) on the T01 listener question.

A feeding buzz is a rapid series of clicks. A small clock change can
substitute a different minute on A when predicting B. If the **start
flag** survives that substitution, I expect a positive surprise on A
to raise the chance of a new buzz on B enough to improve prediction.
Where the flags disagree, keep the full context forecast unchanged and
still score that minute. Shared feeding conditions, dive phase and B
already pursuing prey are the main rivals.

I checked the queue and read [#547](../../theories/current/buzz-within.md),
[#1092](../../theories/failed/reciprocal-clocks.md),
[#1208](../../theories/current/buzz-placement.md), [#1226](../buzz-weights/plan.md)
and #1230, including its .001381 running F versus C gain and nine
clock failures. Here the cue changes only the **current** probability,
with a common history for both forecasts. No agreement scores examined.
Input hashes checked. All encounters already used, none reserved.
This tests a forecast on known minute annotations only.

## Recordings and decision

Use the [per-device inventory and digests](../buzz-interval-plan.md#freeze-the-recordings)
and exactly [#1230's masks and directions](../buzz-history/plan.md#views-and-time-order).
Fit only on [S148M](../../SOURCES.md#s148m-norwegian-minute-records)
(Isojunno and field teams), July 18–19 2005 199a/b/c, July 1–2 and
5–6 2017 182a/b and 186a/b. Weight each target minute once. Evaluate
on [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) (Wensveen
et al. and 3S-2019-OPS), Aug 29–30 2019 241a/b, Sep 1–3 244a/245a,
Sep 12–13 255b/c and Sep 16–17 259a/b. Keep nights, both directions,
sensors and reannotations (S101B, S299R) together. No partial dates.
Exclude all others including single-wearer doubles 248 and 250.

Use field assignments and teams' marks independent of this timing
comparison. Only [241](../../theories/failed/norway-pair-separation.md)
has strong evidence of sustained proximity. No checks of continued
attachment, waveform sample rate, clipping, competing peaks, echoes,
filter delays, direct paths, drift or reception are possible in these
tables. The common 2005 clock discrepancy cancels in relative times.
We cannot infer order at the animals or a response.

At B's minute boundary t, first depth ≥20 m, predict at least one
marked B buzz onset in [t,t+60 s). A zero allows ongoing buzzing.
Require five complete prior B minutes and five A minutes through
the latest one ending ≥30 s before t on each proposed clock. Require
baseline masks, finite depths, strokes and marks. Score known baseline
targets only. Masks are retrospective. Tabulate exclusions by stage
and later losses by cue. Keep only common B targets for comparisons.

## One rule and its falsifiers

1. Shift the second device of each pair by −15, 0, +15 s relative to
   the first, reversing sign on role swap. Use integer tenths of seconds.
   In this range the latest eligible A index can move by at most one
   minute and is monotone. Equal endpoint flags therefore imply agreement
   throughout. Check that the **newest** candidate minute has finished by
   t even at the opposite extreme. Agreement can use a mark with under
   30 s clearance there. The 30 s rule selects each candidate separately.
   These offsets are stress tests, with no measured error distribution.
2. On each clock use #1230's running C probability p (B activity,
   depth, motion and strokes, A history and movement, depth gap and lag).
   Update its five weights using only previous B outcomes in that
   clock's uninterrupted stretches, before restricting to common targets.
   Use #547's q for A's start given those features. With X the selected
   A flag, add log(1.5) × (X − q) to logit(p) **only on agreement**.
   Never feed that adjustment back into C. Also score the same adjustment
   unconditionally and running B-only H. Verify by hiding later marks.
3. Primary saving is C minus gated log loss in nats per target at
   reported times. Average within pair then equally across pairs.
   If a pair has <100 common minutes or <20 agreed flags of either
   value, call coverage inconclusive. Otherwise retire a saving below
   .001 (as in #1230). A candidate must also beat H and the ungated
   adjustment overall, improve on ≥3 pairs including 241, after every
   pair omission, after two B zeros and over C under all 81 device
   settings. Otherwise call a gain at threshold inconclusive.
4. Rotate the gated residual within each contiguous common B stretch
   independently, including zero shifts, 1,999 draws with NumPy
   default_rng(241259). Require add-one upper tail ≤.05. This breaks
   alignment with movement too. Compare B's activity before the nominal
   A minute, immediately before t and in the target. Report both
   directions, .5 misses, counterexamples and the middle 95% of all
   256 ordered whole-pair resamples. No independent-minute inference.
5. Could a different strength rescue the rule? For each of 81 settings
   bound its best saving over a common coefficient in [0, log(3)]
   replacing log(1.5). Use concavity and a tangent upper bound. The
   smallest of those upper bounds limits what **any one** strength can
   save on every setting. This uses outcomes for a ceiling only.
   Repeat for nominal clocks and after omitting each pair. A bound
   below .001 rules out that minimum for this family on these records.

Run `python3 -I experiments/buzz-agreement/score.py "$D" --rows "$D/rows.csv"`
with the two pinned files outside the checkout. Emit source locators,
flags, probabilities and misses. Independently rejoin and recount before
reporting. Next test requires new nearby pairs, continuous synchronized
audio, direct arrivals and prey measurements before any pursuit.
