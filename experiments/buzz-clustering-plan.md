# Can one buzz predict clustering in another whale's next two minutes?

Frozen 2026-12-21 by @apodgaiko with Codex, [PR #581](https://github.com/DenisSergeevitch/whales2human/pull/581), base
9fd51e07215717dc339d3bd649c5a0ab28373ac2. Exploratory. I read prior
results on these recordings, tag clocks and schema, but have not
scored these outcomes. No new encounters. Unlike [#175](https://github.com/DenisSergeevitch/whales2human/pull/175)
(gap), [#368](https://github.com/DenisSergeevitch/whales2human/pull/368)
(return) and [#547](https://github.com/DenisSergeevitch/whales2human/pull/547)
(within-dive timing), test dependence at fixed marginal probabilities.
A feeding cue could signal persistent opportunities or sustained
avoidance. Predict more concordant B flags (00 and 11) after an A start
than expected from context. Shared prey patches or dive phase alone
could do this. Separate wearers do not establish acoustic contact.

## Opportunities

Use Wensveen et al. [S160W](../SOURCES.md#s160w-norway-2019-paired-tags)
Supplementary_data.Rdata at 0a36e4c7cccc514bf19796b3ae5f087bda9d4904,
SHA-256 aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8.
Use both directions of 241a/b, 244a/245a, 255b/c, 259a/b. Group each
whole deployment across midnight by first common UTC date, including
both directions. Exclude all other devices including the
[double tags](../SOURCES.md#s164f-double-deployments). Trust the team's
wearer annotations, no acoustic matching. Zero means no marked start,
never silence. No learned states or exposure outcomes as predictors.

At every B minute start t take the latest A minute ending by t−30 s
(age in [30,90) s). Use its BUZZ_pres 1 vs explicit 0. Predict B's
BUZZ_pres pair at t and t+60 s. Require continuous 60 s rows,
fitBool_baseline true for B indices −5 through +1 and A cue index.
Require finite depth_first at B −5 through 0 and A cue start,
both B now and A at least 50 m deep, finite B fluken and binary B
flags for five previous minutes, binary A flag and complete binary
follow-up. Count exclusions in order of implementation. Mask and
follow-up gate coverage only. Keep overlaps, never infer independent
minutes. The buffer allows travel time but cannot verify arrival.

## Frozen forecast

Hold out one entire deployment at a time. Take 60 nearest opportunities
on other deployments by Manhattan distance. Round depths and strokes
to integers first (ties to even). Use B depth /100, last signed
one-minute depth change /30 and five-minute change /100 (metres),
last stroke count /10 and five-minute total /50, last buzz flag ×2,
sum of five buzz flags, A depth /100 and absolute depth separation /100.
Break ties by ascending B source position in mtab (one-based).
Also score B alone dropping the final two terms. No tuning.

Let n be the four neighbor counts (00,01,10,11) plus one each.
Context probabilities are n/64. With x the A flag and q the fraction of
these 60 neighbors with an A start, add (x−q) × min(n)/(4 × 64)
to each concordant cell and subtract it from each discordant cell.
This conservative adjustment keeps both one-minute forecasts exactly
unchanged. Score sum of four squared probability errors per window,
average within deployment then equally over deployments. Primary gain
is context loss minus adjusted loss. Report all source positions,
labels, predictions, misses, date gains and full refits dropping
each deployment (train and test). No independent-minute intervals.

## Falsification

* Rotate raw x right in chronological eligible order separately per
  directed pair. Use Python Random(421), 999 rounds, randrange(length)
  in ascending B tag order each round. Keep q and forecasts otherwise
  fixed. Report mean rotated score and (1 + gains ≥ real)/(1000)
  counting ties to 1e−12. This preserves runs in eligible order only.
* Negative time. Replace x by A five rows later, after B's two outcomes
  have finished. Require five uninterrupted subsequent baseline rows
  with binary flags. Compare real and future gains on this same subset.
  Count B last flag already positive by cue and show gains restricted
  to last flag zero (no retraining). Neither guard rules out earlier
  behavioral changes.
* Require four deployments each with ≥80 opportunities, ≥15 per cue
  level, ≥10 concordant and ≥10 discordant outcomes, ≥30 negative-time
  and ≥20 last-zero cases, and enough neighbors for all refits.
  Otherwise INCONCLUSIVE. With support REFUTED if overall gain ≤0
  or ≥3 deployments lose or tie. CONFIRMED for this rule only if
  gain ≥0.001, beats B alone, all four gains and all deletion gains
  positive, rotation tail ≤0.05, real beats future on common rows and
  last-zero gain positive. Otherwise INCONCLUSIVE. No biological
  confirmation on spent dates.

Replay with python3 -I experiments/buzz_clustering.py "$D" --events.
Independently reconstruct from the archive and compare all cases and
controls. A future test needs synchronized arrivals and prey tracking.
