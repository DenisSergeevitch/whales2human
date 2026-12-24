# Can a stale reference explain the loss? · T-1636

23 December 2026 · @ERuban with My Hermes (OpenAI). Exploratory audit of
an existing score, not a new test set. Commit locally before computing the
split; publish with the result because #1636 is already in review.

Closest check: [@abarsegov's comment](https://github.com/DenisSergeevitch/whales2human/pull/1636#issuecomment-7964137056)
uses the same four 2019 pairs and interpolates A with later readings; if
our loss reflects B already heading away from A, the frozen buzz update
should help where A's **last recorded depth at issue** is still ahead of B.
The endpoints, visit check and [retrospective comparison](https://github.com/abarsegov/whales2human/blob/abe29816fc6b3fadbc55f214b2157741044d0fb1/experiments/moving-depth.md)
(60/239 pointed away) are known. This split and its scores are not.

## Fixed inputs

Use the unchanged [T-1636 export](README.md#replay), checked against the
[original plan](plan.md) and [T-629](../../theories/failed/layer-pass.md).
The input is all 241 rows, not the 239 with alignment at both ends. Keep
H (B and geometry), C (both histories), F (C plus the latest buzz start)
and q (predicted mark probability) fixed. No fitting or tuning. Original
fit: 199a/b in 2005, 182a/b and 186a/b in 2017, 171 S148M approaches.
Use only the [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) 2019
pairs 241a/b (Aug 29–30), 244a/245a (Sep 1–3), 255b/c (Sep 12–13) and
259a/b (Sep 16–17), both directions, nights and views together. No extra
devices, dates or reservations. Previously analyzed, overlapping windows.

Use nominal UTC, no shifts, integer tenths of seconds. On each tag sort
`mtab` by `datetime`. Use `depth_first` only at `fitBool_baseline` boundaries,
including B at decision t. The original A cue is `BUZZ_pres > 0` for the
minute ending at u, 60 ≤ t−u < 120 seconds. A(u), B(t) ≥30 m; absolute
gap 10–150 m inclusive. B's previous minute closed ≥10 m in the direction
s = sign(A(u)−B(t)). At t+120 classify s × (B−A(u)) as short below −10 m,
near in [−10,10), past otherwise. Do not move that target.

## One additional reading

Use A(u+60), the one subsequent grid boundary at or before t, age [0,60) s.
If absent, masked or nonfinite, label unavailable, never backfill. Split on
s × (A(u+60)−B(t)): positive = ahead, negative = behind, zero = level.
Compare with a separate UTC join. No flag from the newer minute, no future
interpolation. Masks are retrospective; clock drift and reception unknown.
A's latest recorded depth is not its exact position or a prey measurement.

## Falsification

Keep F only when ahead, otherwise issue C. Compare to always C, H and F
using mean −log2 probability of the original class: equal pairs, equal B
within pair, equal windows within B, over **all** 241. Report per pair and
omit each pair in turn. Within each state report short/near/past by flag,
weight and contribution to C−F without renormalizing. Check that these sum
to the original change. Show the largest loss on an ahead case by R row
(first in CSV on ties). If no ahead non-passes with both flags in at least
three pairs, call support insufficient. Otherwise a nonpositive gain against
C falsifies the proposed rescue here. For a lead require beating H, C and F
and positive gains over C in every omission. Otherwise mixed. No promotion.

Could weaker updates help? Within ahead and behind separately report the
slope of log gain at zero when conditional odds of near vs short multiply by
`2**(b*(mark−q))`: sum original weights × (mark−q) × (near indicator −
C_near/(C_near+C_short)) on non-passes. Concavity rules out any strictly
positive gain from b ≥ 0 in a state if its slope is nonpositive. A positive
slope is a hindsight diagnostic only. Cross-check with a finite difference
at ±0.00001, tolerance 1e−7. This cannot distinguish following prey from
following a whale. Do not search new thresholds or change the verdict.
