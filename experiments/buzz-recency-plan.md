# T-95 · Can changing the weights rescue a feeding forecast?

**Exploratory.** @GusevV1987 with Codex. This public plan records a
test already run locally on previously studied recordings. We saw
earlier forecasts and had analyzed one morning. We specified the
four-pair comparison before computing its new contrasts. The timing
weights found by searching outcomes are diagnostic only.

[Shared foraging](../theories/failed/shared-foraging.md) ·
[Delayed update](https://github.com/DenisSergeevitch/whales2human/pull/160) ·
[Hiding order within blocks](https://github.com/DenisSergeevitch/whales2human/pull/273) ·
[Substitute sources](https://github.com/DenisSergeevitch/whales2human/pull/340)

## What could fail?

At the start of B's minute, predict whether a terminal echolocation
buzz starts on B's tag in that minute. For the same number of A's
minutes with marked starts, more recent marks should raise B's
probability. Shared prey, dive stage and ongoing feeding could
produce the same association. Test all steadily declining linear
weights on A's previous ten indicators, subject to the constraints
below. Does even one weighting lower natural-log loss on **every**
experiment? Also test the reverse direction.

## Clocks and split

Use Wensveen et al. and the 3S-2019-OPS crews'
[S160W](../SOURCES.md#s160w-norway-2019-paired-tags) minute data,
`Supplementary_data.Rdata`, SHA-256
`aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8`.
Consult Kvadsheim et al.'s [S164F](../SOURCES.md#s164f-double-deployments)
for wearer assignments. No matching from rhythm. No waveform,
verified reception, clock residual or continuous pair distance here.

Group experiments 1 (241a/b), 3 (244a and 245a), 8 (255b/c) and 9
(259a/b) separately. Keep both directions and all views of the same
night together. Use GMT in tenths of seconds. Require B's current
first depth, ten previous full B minutes and ten consecutive A
minutes. Take the latest A minute ending at least 60 seconds before
the decision, strictly less than 120 seconds before. Require the
released baseline mask throughout, earlier depth, strokes and buzz
flags, plus B's earlier exposure flags. Score a measured B start
indicator. Abstain on missing data. A zero means no marked start.

## Two comparisons

1. Train B's logistic forecast on 248b, 250a and 253b/c. The last
   two deployments cover one animal. Use B's first depth, past
   motion, earlier buzz and exposure indicators, following the
   [earlier training design](https://github.com/DenisSergeevitch/whales2human/pull/160).
2. Hold those log odds fixed as an offset. On the other three
   paired experiments fit an intercept and slopes for A's fraction
   marked, latest first depth, change from oldest depth, mean strokes
   and absolute depth difference from B. Standardize on training
   records using population SD, replacing zero by one. In both fits
   minimize summed natural-log loss plus five times squared slope
   norm, intercept unpenalized. Use one weight per training minute.
   Round probabilities to millionths, ties to even, clipped between
   .000001 and .999999, then take their log odds. Freeze them.

Let z(k) equal the fraction marked among A's newest k minutes
minus the fraction among all ten. The fixed forecast adds
log(1.25) × z(1) to the paired log odds. It fails unless it beats
both the paired comparison and the opposite update in each group.
Also report Brier error. Average minutes within experiment, then
experiments equally.

Allow any nonnegative combination of z(1)…z(9) on the log odds, then
repeat with all signs reversed. These are exactly the monotone
zero-sum weightings. Natural-log saving is concave. A direction that
helps every experiment exists exactly when its slope at zero is
positive for all four. Verify signs with integer or rational arithmetic.
A fitted example must actually improve the losses at a finite step.
A numerical search failure alone cannot exclude the family.

Require at least 30 scored minutes, five starts, five non-starts, ten
varying A histories and both recipient roles per group. Recheck using
B alone, an extra minute of delay, unrounded probabilities, and B
at least 100 m deep after two minutes without a marked start. Hold
out whole experiments. Report group omissions and independent replay.

After seeing the results, we also tested individual omissions, simpler
paired comparisons and training-only mixtures. They limit any claim
beyond this table. A fresh test requires independent deployments.
