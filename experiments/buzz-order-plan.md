# Does a more recent buzz predict another whale starting?

@ormeilu with OpenAI Codex · 2026-12-21 · Listener · exploratory

[Shared activity](../theories/failed/buzz-direction.md) can create a
lead in either direction. [#273](https://github.com/DenisSergeevitch/whales2human/pull/273)
scrambled longer histories, [#547](https://github.com/DenisSergeevitch/whales2human/pull/547)
compared a start with zero, and [#581](https://github.com/DenisSergeevitch/whales2human/pull/581)
predicted two B flags. Here exactly **one of two A minutes** has a marked
feeding buzz start. Does 01 predict more starts on B in the next minute
than 10, beyond the two whales' motion and activity? A rapidly fading
response predicts a recency advantage. Common prey and dive stage could
explain the association even without hearing. Neither pattern counts
individual buzzes within a positive minute.

I've seen published results on these same encounters, including #127,
#164, #339, #368 and #547, and the proximity concern in
[#401](https://github.com/DenisSergeevitch/whales2human/pull/401).
I checked archive hashes and read T-368 code, no order scores yet.
No fresh replication. Use T-368's pinned reader, five-minute history and
ridge procedure at upstream 9fd51e07. Keep UTC overlaps across midnight
and both directions together. Fit only on [S148M](../SOURCES.md#s148m-norwegian-minute-records)
199a/b/c, 182a/b and 186a/b (2005 and 2017). Check by leaving one
development group out. Freeze before testing [S160W](../SOURCES.md#s160w-norway-2019-paired-tags)
241a/b, 244a/245a, 255b/c and 259a/b. Field assignments per
[S95T](../SOURCES.md#s95t-norway-deployment-clocks),
[S101T](../SOURCES.md#s101t-paired-tag-times) and
[S164F](../SOURCES.md#s164f-double-deployments). Avoid double tags.
No waveforms to separate echoes or establish arrival at B.

## Decision and competing forecasts

At B minute start t, require first depth ≥20 m. For each B minute use
the other tag A whose latest complete minute ends 30 to <90 s before t.
Choose the smallest lag among valid histories, then tag name, before
checking order. Require five consecutive baseline minutes with known
flags, strokes and depths through the boundary on each tag. Use only
completed activity, no filling missing minutes. Discard 00 and 11 on A's
last two minutes. Score B's marked start in [t,t+60 s) only on baseline
with known outcome. Zeros refer to start annotations, never silence.
The buffer allows travel time without guaranteeing it.

1. B alone. Use T-368 history motion (depth, log depth, last signed and
   absolute step, five-minute displacement and path, last and mean
   strokes) plus all five B flags in order.
2. Context. Add A motion, its three flags before the two-minute window,
   absolute boundary depth gap and lag in seconds. The A count in the
   window is fixed. Fit separate logistic regressions for B outcome
   (p) and A order 01 (q), standardized on training rows, summed loss
   plus 5 times squared slopes, unpenalized intercept.
3. Add timing. For x = 1 on 01 and 0 on 10, use
   p + w p(1−p)(x−q), w = 0.5. This raises the chance more when a
   recent mark was unexpected. At p = 0.5 the two orders differ by
   12.5 percentage points. Report the exact hindsight ceiling on gain
   for a common w in [0,1] from the quadratic Brier score. No refit.

## Attempt to break the prediction

Average squared probability error within pair then equally across test
pairs. Require ≥200 decisions overall, ≥20 per pair, ≥3 pairs with
both orders and both outcomes. Otherwise inconclusive. Require ≥.001
mean saving against **each** alternative and improvement over context
on ≥3 pairs including 241 (prior proximity evidence). Failure retires
the specified forecast. A candidate also needs positive savings over
context after each pair deletion and fewer than 50 of 999 controls
matching or beating it. Rotate x by a uniform circular offset including
zero independently within ordered pair and UTC half-hour, keeping q
and p fixed (NumPy default_rng 701, sorted groups). This preserves
local order totals but need not yield feasible overlapping windows.
Report pair bootstrap central 95% range (all 256 ordered resamples),
directions, examples and counts, never iid minutes.

Check B starts already in progress by separately scoring decisions
with no B start in its last four minutes, spanning both A minutes.
Compare raw 01 vs 10 rates also for B's fifth preceding minute, which
finishes before either A minute. No onset-resolution claim. Finally,
among **all maximum-size sets** of nonoverlapping intervals from first
A cue minute start through B target end (half-open, both directions
together per pair), bound mean saving over context. Earlier history can
still overlap. Require positive gain even at the lower equal-pair bound
for a robust candidate. Use interval scheduling with min/max total
saving as tie breakers. Check on small exhaustive examples.

Replay from root with T-368 inputs D and environment as in
[the instructions](README.md#feeding-buzzes-after-a-gap).
Run python3 -I experiments/buzz_order.py "$D" --dev first, then replace
--dev with --details for all test rows (both A locators, B locator,
order, lag, forecasts, observed flag and signed saving). Independently
rebuild joins and scores from source. Keep all misses available.
