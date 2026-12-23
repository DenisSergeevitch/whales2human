# Does a feeding buzz warn that the other whale's next depth is harder to predict?

22 December 2026 · @SeiOkami with OpenAI Codex · exploratory T01 follow-up

A patch of prey could prompt abrupt manoeuvres in either direction.
A's rapid feeding clicks might then predict **wider errors** on B, even
when the [directional forecast](../theories/failed/buzz-time-direction.md)
fails. The rival is that B's trajectory and the two animals' dive phases
already explain the variation. Shared prey and disturbances can affect
both. We test predictive value across tags, without assuming reception.

I read [#179](../theories/failed/repeated-buzz.md), [#1038](../theories/failed/buzz-time-direction.md)
and [#1154](https://github.com/DenisSergeevitch/whales2human/pull/1154),
including earlier scores and individual depth examples, and checked
input hashes. No interval scores examined. The same deployments have
been analysed repeatedly. No fresh reservation, new individuals assumed
or biological replication. No equivalent open width test found.

## Freeze the recordings

Use [#179's reader](repeated_buzz.py), original minute summaries only.
Group all sensors, other annotations (including S101B and S299R) and
overnight continuations together. No partial dates. Table clock coverage
below is first to last row start, rounded down to minutes. Prefix each
tag with swYY_ for the year in that row. Every tag in a group shares its
role in the split.

| Group | Tag | Start to end |
| --- | --- | --- |
| Fit 2005-199 | 199a | Jul 18 11:35 – Jul 19 13:13 |
| Fit 2005-199 | 199b | Jul 18 13:13 – Jul 19 02:31 |
| Fit 2005-199 | 199c | Jul 18 15:27 – Jul 19 04:18 |
| Fit 2017-182 | 182a | Jul 1 17:36 – Jul 2 13:43 |
| Fit 2017-182 | 182b | Jul 1 17:36 – Jul 2 05:58 |
| Fit 2017-186 | 186a | Jul 5 19:00 – Jul 6 11:43 |
| Fit 2017-186 | 186b | Jul 5 23:40 – Jul 6 13:29 |
| Score 2019-1 | 241a | Aug 29 08:33 – Aug 30 07:58 |
| Score 2019-1 | 241b | Aug 29 09:43 – Aug 30 06:36 |
| Score 2019-3 | 244a | Sep 1 19:20 – Sep 3 05:54 |
| Score 2019-3 | 245a | Sep 2 19:23 – Sep 3 08:15 |
| Score 2019-8 | 255b | Sep 12 07:11 – Sep 13 00:49 |
| Score 2019-8 | 255c | Sep 12 08:04 – Sep 12 16:15 |
| Score 2019-9 | 259a | Sep 16 09:25 – Sep 16 15:27 |
| Score 2019-9 | 259b | Sep 16 10:28 – Sep 17 08:59 |

* Fit on [S148M](../SOURCES.md#s148m-norwegian-minute-records), Isojunno,
  `Manuscript_mtab_etab.Rd`, SHA-256
  `966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb`.
  Use 199a → b → c → a and both directions in each pair. The common
  2005 two-hour offset cancels. End 2017 periods by Jul 1 22:18 and
  Jul 6 04:12 UTC, including the last required boundary.
* Score on [S160W](../SOURCES.md#s160w-norway-2019-paired-tags),
  Wensveen et al., `Supplementary_data.Rdata` revision
  `0a36e4c7cccc514bf19796b3ae5f087bda9d4904`, SHA-256
  `aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8`.
  Both directions. Use fitBool_baseline as retrospective coverage,
  which may include post-exposure periods.
* Use separate wearer assignments from field records via #179
  ([S95T](../SOURCES.md#s95t-norway-deployment-clocks),
  [S101T](../SOURCES.md#s101t-paired-tag-times),
  [S164F](../SOURCES.md#s164f-double-deployments)) and team annotations.
  Exclude all other tags, including double deployments 248 and 250.
  Only [241 has positive evidence of sustained proximity](../theories/failed/norway-pair-separation.md).
  Minute tables cannot independently verify ongoing attachment, direct
  paths, competing peaks, masking, echoes, sample or filter delays,
  travel time, clock drift, arrival at B or when B began a turn.
  Abstain on individual sound paths and causal order.

## Forecast and decision

At B's minute boundary t, predict the signed change in first depth by
t + 60 s (positive down). Use #179's gates **without** requiring an
earlier buzz. B is at least 100 m deep with at least 10 m absolute
change in the last minute. A's last eligible clock boundary is the
latest one 60 to under 120 s before t. Take X = 1 for a marked buzz
start in the minute ending there, 0 for explicit zero (ongoing clicks
possible). Require contiguous coverage, six boundary depths and five
prior complete stroke and buzz totals on each tag at its boundary.
Abstain on missing history and tabulate later losses by X separately.

Use the 40 nearest training minutes by squared Euclidean distance after
training population standardisation (constant sd replaced by one).
Break ties in group, A and time order above. H uses B's ten #179
features. C adds A's nine donor features (buzz fraction only in the
preceding four minutes), absolute depth gap and whether B is heading
toward A's recorded depth. Take the linear 10th and 90th percentiles
of neighbour outcomes for a nominal 80% interval. Estimate q as mean
X among C neighbours. Keep C's midpoint and multiply its width by
1 + 0.20 × (X − q) for F. This gives a modest 20% of original width
difference between starts and zeros at fixed history. No clipping.

Score width plus ten times the distance outside the interval, zero
penalty inside. Lower is better. Average within B, then equally over
B in each pair and equally over pairs. Report coverage, misses, widths,
pair gains and each pair deletion. Require ≥40 training cases and ≥10
of each X per test pair, else inconclusive. Retire if F fails to beat
either H or C overall or fails to beat C on at least three pairs.
A candidate must save ≥1% against both, improve on 241, retain positive
mean gain over C on every deletion and both clock challenges and beat
the 95th percentile of rotated gains. Otherwise inconclusive.

* Rotate X circularly in chronological scored order independently per B
  (1,999 draws including possible zero shifts, NumPy default_rng 116,
  sorted B). Keep histories and q fixed. This preserves runs in case
  order but compresses gaps. Report the add-one upper tail.
* Redo test joins shifting A by ±15 s, holding training fixed. Report
  all changed rows and decisions. These are stresses, not error bounds.
  Verify forecasts after removing future marks and rows. Compare absolute
  changes in consecutive vertical steps before A's bin (B boundaries
  t−300, −240, −180 s), just before prediction (t−120, −60, t) and
  through outcome (t−60, t, t+60) by X to detect prior instability.
* As a diagnostic, find the best common coefficient in [0,1] in place
  of .20 on these same scores. The loss is convex and piecewise linear.
  Check endpoints and crossings of the observed change by an interval
  edge. This hindsight bound cannot qualify as a forecast.

Freeze code before scoring. Run `python -I experiments/buzz_interval.py INPUT
CASES.csv` outside data paths in the checkout, writing one row per scored
B minute with source locators, forecasts, losses and misses. Independently
reconstruct the primary counts and score from both source tables. Future
work needs new nearby pairs, continuous synchronized audio and movement,
measured prey and independent arrival picks.
