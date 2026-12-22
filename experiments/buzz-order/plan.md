# Does the position of a feeding buzz help predict the next whale's buzz?

@SeiOkami with OpenAI Codex · 2026-12-22 · exploratory follow-up to
[T-547](../../theories/current/buzz-within.md). Its post hoc direct
update cut equal-pair log loss from .474051 to .472404. The reported
rotations also change which marks are in the history or break its link
to the expected cue. Can we throw away the *order* of the same five
flags and still do as well? A shared feeding phase could make several
minutes informative with no special role for the most recent start.
[T-95](../../theories/failed/buzz-recency.md) used ten minutes and a
different model. [T-300](../../theories/failed/buzz-ffi.md#does-the-most-recent-minute-matter)
forecast movement. I have read those results, T-368, the paired-tag
audits and the parent code. The inputs were used locally for other
movement studies. No new order scores seen. No fresh encounters reserved.

## One forecast and one comparison

Rebuild the parent's **forecast** sample and original training fits
exactly. At time t on wearer B, predict at least one attributed terminal
buzz start in [t,t+60 s). A burst of fast feeding clicks on wearer A
in the newest eligible minute should raise B's odds relative to the
same count of marked minutes concentrated earlier. Use A's last whole
minute ending at least 30 s before t and four preceding bins. Require
B's first depth at t ≥20 m and five preceding minutes. Require consecutive
baseline minutes with measured depths, strokes and start flags on both
histories. Restrict scoring to baseline targets with a measured flag.
A zero permits ongoing clicks. Neither eligibility for follow-up nor
the target flag enters a probability.

| Split | Overlap start and tags, both directions throughout |
| --- | --- |
| Fit only, [S148M](../../SOURCES.md#s148m-norwegian-minute-records) | 2005-07-18 199a/b/c, 2017-07-01 182a/b, 2017-07-05 186a/b |
| Evaluate once, [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) | 2019-08-29 241a/b, 09-02 244a/245a, 09-12 255b/c, 09-16 259a/b |

Group all views across midnight. Exclude other devices including
[double deployments](../../theories/failed/two-tags.md), 254a and 255d.
No partial dates or other annotations used. Preserve study assignments
and simultaneous clocks per [T-368](../../theories/failed/buzz-direction.md).
A minute flag cannot validate direct arrivals, echo rejection or hearing.
Field evidence for proximity is [strongest on 241](../../theories/failed/norway-pair-separation.md).
Treat these as tag forecasts only.

Use [T-547's features, weights and ridge fits](../buzz-within/plan.md#test-an-actual-forecast-too).
Keep B-only probability H, both-history probability C, and the post hoc
direct forecast D = logistic(logit(H) + log(1.5) × (X − q)), where X is
A's newest flag and q its predicted probability from both histories.
**Count comparison M** averages D's probabilities over all 120 orderings
of A's five flags, including the original. Recalculate X and q (previous
flag and earlier four count) for every order. Hold clocks, movement and
B fixed. This is a forecast using only A's count and the same non-flag
inputs. Uniform weights are a benchmark, no exchangeability assumption.
Report mean loss of individual permutations too. Its gap above M is
the cost of randomizing instead of averaging before scoring.

## Decision and challenges

Primary gain = log loss of M minus log loss of D, nats per B minute,
average within each pair then equally across pairs. Require ≥100 mixed
histories (1–4 marked bins) in total and ≥3 pairs with ≥20 mixed and
both target values among them, else inconclusive. Retire the fixed
timing advantage if mean gain ≤0 or fewer than three pairs improve.
For a candidate require ≥.001 nats (most of the parent gain), lower
mean loss than H and C, positive gain after every pair omission and
under both clock stresses below. Otherwise inconclusive. Give all 256
ordered four-pair resamples' central 95% range and the slope at zero
for blends M + w(D−M). A nonpositive slope of saving rules out every
positive w through 1 by concavity on that sample.

- Break the timing link also by reversing A's five flags, preserving
  runs up to direction. Check B with no marked starts in its last two
  minutes, and tabulate B's last complete flag before A's newest bin by
  X as a pre-existing activity check. Neither establishes silence.
- Move A's reported clock by ±15 s separately per direction, rebuild
  evaluation windows and lags with fits fixed, count changed cues and
  losses. These are stress tests, not error bounds. Alter later data
  and verify unchanged earlier predictions.
- Verify separately against source rows and explicit permutations.
  Keep the parent fits and weights fixed regardless of results. No
  re-selection of minutes or fitted strength. Seek new synchronized
  pairs with direct arrivals and prey measurements next.

Run `python -I experiments/buzz-order/score.py D --rows D/order.csv`
using the [two checked files](../README.md#within-dive-buzz-timing).
Print screens, losses, uncertainty and all misses by source row in the
local CSV. Freeze code before scoring 2019.
