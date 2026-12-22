# Can another whale's clicks beat a running estimate of feeding activity?

2026-12-22 · @storozhukkk with OpenAI Codex · exploratory

A feeding buzz is a rapid series of clicks. [#547](../../theories/current/buzz-within.md)
found a small **post hoc** gain from A's latest marked buzz start in
predicting B's next one. [#1208](../../theories/current/buzz-placement.md)
held B's eventual total fixed when scoring. Could B's **past** results in
the same dive already tell us how productive this patch is? I predict
that an unexpected start on A still raises B's chance enough to improve
a forecast that learns from every completed target minute so far.

I read those results (including .474051 vs .472404, earlier activity
and clock sensitivity), [#339](../../theories/failed/buzz-copy.md),
[#1180](../../theories/current/buzz-order.md) and open
[#1226](https://github.com/DenisSergeevitch/whales2human/pull/1226)
on A's timing weights. I checked the queue, code, coverage and hashes.
No running estimates scored. All groups are spent including in this
owner's #481 and #1203 studies of movement. No claim to fresh data,
independent whales across years or replication.

## Views and time order

Use the [per-tag coverage and digests](../buzz-interval-plan.md#freeze-the-recordings)
with **#547's** masks and directions. Fit only on Isojunno and field teams'
[S148M](../../SOURCES.md#s148m-norwegian-minute-records) baseline minutes
on 2005 Jul 18–19 (199a/b/c, all six directions, weight each B minute
once), 2017 Jul 1–2 and Jul 5–6 (182a/b, 186a/b). Score Wensveen et al.
and 3S crews' [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
2019 Aug 29–30 (241a/b), Sep 1–3 (244a/245a), Sep 12–13 (255b/c) and
Sep 16–17 (259a/b). Use both directions per pair. Keep sensors,
overnight continuations and reannotations including S101B and S299R
together. No partial dates. Exclude all others including 254a, 255d
and [single-whale doubles](../../theories/failed/two-tags.md) 248/250.

At B minute start t with first depth ≥20 m predict a marked start in
[t,t+60 s). Require five preceding complete B minutes and five A minutes
ending with the latest complete minute at least 30 s before t. Require
baseline, depths, strokes and start flags. Score only known baseline
outcomes. Report later losses by cue. Zero allows ongoing clicks.
The masks (Session or fitBool_baseline) are retrospective and can
include post-exposure periods. Use field wearer assignments and study
annotations independent of synchrony. Only [241](../../theories/failed/norway-pair-separation.md)
has strong sustained proximity evidence. Table clocks use 0.1 s steps,
with a shared offset in 2005. No raw waveform, continuous attachment
check, filter or drift bounds, separation of competing arrivals, echo,
clipping, masking or propagation test. Abstain on reception and which
event physically began first. Shared prey, disturbance or dive phase
could drive both wearers.

## Forecast and decision

Reuse [#547](../buzz-within/score.py) and [#1208](../buzz-placement/score.py)
for screening and training. H uses B's depth, changes, strokes and
recent flags. C adds A's movements, earlier flags, lag and depth gap.
D adds log(1.5) × (X − q) to H's log odds, where X is A's last flag
and q its probability from C's features. Also test C plus the same cue.

For **each** forecast separately, mix five versions multiplying its
odds by 1/4, 1/2, 1, 2 or 4. Start uniformly at the first scored minute
of each uninterrupted stretch on B. Reset after any gap. Issue the
weighted mean probability **before** observing B's flag. Then multiply
each weight by the probability it assigned to that observation and
renormalize. This allows persistently richer or poorer feeding within
a stretch. No parameter tuning. Compare adaptive D with adaptive H,
also report fixed H, D, adaptive C and adaptive C plus cue.

Primary saving = adaptive H minus adaptive D log loss in nats per
minute. Pool directions within pair, then average four pairs equally.
Require ≥.001 (about one nat per thousand forecasts, similar scale to
#1226). Below that retire the proposed minimum. Inconclusive if any
pair has fewer than 100 minutes or 20 of either cue. A candidate also
requires positive savings on ≥3 pairs including 241, all four omissions,
after two B zeros, against fixed H and adaptive C overall, and under
all clock settings below. Otherwise call a gain above target inconclusive.
Report central 95% of all 256 ordered whole-pair resamples, directional
results and misses at probability ≥.5. No independent-minute inference.

* Compare B activity before A's minute and at decision. Rotate X − q
  circularly within each B stretch, preserving its order up to a cut.
  Recompute adaptive D for 1,999 independent sets of shifts (include
  zero, NumPy default_rng seed 417). Require add-one upper tail ≤.05.
  This is a timing stress test. Rotation breaks links with movement.
* Change the second tag's clock relative to the first by −15, 0 or
  +15 s per pair, opposite signs on role swap. Use all 81 combinations.
  Rebuild histories on each clock, compare on common B rows after
  sequential scoring. Require positive savings throughout. No claim
  these are measured bounds.
* Hide later marks and verify decisions. Check sequential loss by
  independently marginalizing the five whole-stretch likelihoods and
  recount from original row locators. Report examples and exclusions.

Run `python3 -I experiments/buzz-history/score.py "$D" --details` with
both checked files outside the checkout. Emit A/B row names, flags,
predictions and misses for every scored opportunity. If this fails,
retain the failure. A biological test would need new nearby pairs
with synchronized audio, prey measurements and resolved arrivals.
