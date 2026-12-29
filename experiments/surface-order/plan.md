# Does a longer coda followed by a shorter one predict another whale staying shallow?

27 December 2026 · @ormeilu with OpenAI Codex · exploratory support audit for
[T-2642](../../theories/current/largest-hidden-effect.md) and
[T-2691](../../theories/current/known-caller-dive.md).

**Closest result.** On the same 14 Dominica days as [#3087](../departure-own-history/),
which found one departure against 1.78 expected after conditioning on recent
wearer calls, more continued shallow stays after high then low click count
than after the same two counts reversed at like movement and calling histories
would distinguish an ordered cue from an exchange that just marks a shared surface state.

I have read that result, the earlier 1 vs 5.95, [the fade](../../theories/failed/silence-before-leaving.md),
the [movement guide](../../theories/current/listener-summary.md), the within-coda
[order test](../../theories/failed/depth-order.md), [#3074](../../tools/coda-pairs.md)
and [#3525](https://github.com/DenisSergeevitch/whales2human/pull/3525)
(changes in timing on paired tags on 19 and 31 March and 1 April 2015).
[#3592](https://github.com/DenisSergeevitch/whales2human/pull/3592)
studies coda transitions themselves. I checked the log, faults, open PRs,
[#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062),
file availability, header and published summaries. No new scores yet.
The shortest chain that can be reversed has two codas. A decreasing count
could mark continued social contact if longer endings instead mark a transition
to travel. This direction is conjectural. Two calls alone cannot separate an
order effect from the last count. Even a win would need triples ending alike.

## Inputs and split

Use only the spent [#3087 roster](../departure-own-history/plan.md) from
the Dominica Sperm Whale Project. Assayag, Gero, Paradise and Diamant
[S19A](../../SOURCES.md#s19a-retagged-deployment), pinned retag.csv (dataset
terms unclear, link only), Jacobs et al. [S06](../../SOURCES.md#s06-depth-and-posture)
v2 pressure (CC BY 4.0). Check [hashes](../inputs.sha256) before use.
Take only MATs needed for acoustic candidates or their paired views.
Group by deployment calendar day, including all S01 and S28V aliases.
No fit, holdout or reservation. Use these keys, ignoring mixed Date strings.

* 2014 Apr 16 106ab, Apr 24 114ab, Apr 29 119ab
* 2015 Mar 2 061b, Mar 19 078abc, Mar 26 085a, Mar 31 090ab, Apr 1 091ab,
  Apr 7 097a, Apr 10 100ab
* 2016 Apr 12 103a, Apr 24 115b, May 12 133a, May 13 134a

No 133b (missing Focal). Treat all perspectives on a date as dependent.
Repeat dropping the most candidate-rich scored day (ties earliest calendar
date) and report each date. Animals and social units can recur.

## Decision clock

* On recipient B's tag take every two adjacent rows in start order
  (file line breaks ties) **within one Tag, nonempty Bout and Whale ≥2**,
  both Focal 0. A is that local nonwearer role only. Never bridge a rejected
  row of that role. Other roles may intervene. Time zero is sample 0, no
  cross-tag shift. End = TsTo + Duration. Require 3–41 clicks per member,
  each listed first n−1 gap ≥15 ms, duration positive and within 10 ms of
  their sum. Require unequal nClicks, no overlap between members, and reject
  either if any other row on the tag starting before decision overlaps its
  closed interval expanded by 10 ms (missing duration counts as zero).
  Exclude sw061b data lines 52 and 129 (header line 1) and also their
  successors 53 and 130 to cover indexing conventions.
* Decision t = floor(second end)+2 seconds, a full second or more for
  completion. Require first start ≥t−60 and no later start by the same
  role before t. Use the original local rows for these retrospective screens.
  This assumes availability of annotations by t, not online identification.
  Focal can track loudness. Missing marks, hidden echoes, confused voices,
  direct arrival, travel time and filter delay remain unresolved. No inference
  of silence, hearing or identity. Never extrapolate a caller number between bouts.
* Use [s06.py](../../tools/s06.md) repairs faults and end, only p and fs.
  Average samples with floor(index/fs)=s, complete seconds only. Restrict
  to [on_whale_s,off_whale_s) in [deployments.csv](../behaviour-labels/deployments.csv)
  intersected with repaired file, and truncate 078c at 16346. Do not span
  6432 on 091a (same skip on this tag's coda and movement clocks).
  Require finite B data for [t−120,t) then [t,t+151), counting losses separately.
  Require B ≤10 m both at s=floor(first start)−1 and t−1 with p(s)−p(s−10)
  <1 m at each, following the [stillness rule](../departure-own-history/plan.md).
  Also require ≤10 throughout between those checks. This is shallow residence,
  not a diagnosis of sleep.
* **Paired subset.** For each member require exactly one S19A counterpart
  from [the pair list](../../tools/coda-pairs.csv), no part, both on the
  same other tag, both Focal 1 with matching click counts in order. Reject
  ambiguous double credit in the broad screen too (any partner Focal 1
  on a B Focal 1 row is never evidence for A). Require identical B and A
  stillness and past coverage rules on A's local clock at its corresponding
  marks, without requiring future A data. Require clean A marks by the same
  gap and overlap rules. Do not pool tags as extra trials. This is retrospective
  corroboration only. Neither labels nor matching establish a known caller.

## Comparisons and failure

First show all candidate windows, both orders by date and number of exits,
including overlaps. B stays if no run of ten consecutive seconds >10 m starts
in [t,t+120). This filters brief excursions. Separately count the
[T-2691](../../theories/current/known-caller-dive.md) proxy, a crossing from
<30 to ≥30 m in that window, remaining ≥30 through second +30 and deepening
≥10 m from crossing to +30. Score only the first endpoint.

Count all opposite-order pairs with identical sorted nClicks, then require
same B tag and disjoint windows (t separation ≥271 s), then the following
exact strata. Give counts before and after each restriction. At t−1 use
depth ≤2 vs deeper, ten-second change ≤0 vs positive, and seconds since last
≥50 m in the past 120 s (≤60 vs older or unseen). Match the separation of
the two ends (≤10 vs longer). For Focal 0 and 1 separately use all listed
ends in [t−120,t), counts capped at 3 for each of the last and penultimate
60 s and recency ≤10, >10 to 60, >60 to 120 or absent. These are counts,
density and recency of listings. Include both candidate codas. Also match
the number of this A role's starts since t−60 before t capped at 3.
For paired comparisons require same companion tag and match that tag's
depth, change and deep-history strata too. Never relax a gate to get cases.

Within each tier (full history and paired) separately sort eligible edges
by absolute t gap then earlier t, later t, tag and earlier then later second
member line number. Greedily retain edges with no window overlap with
previously chosen members on that tag. Report both locators, both outcomes,
ties and misses. Predict greater persistence after decreasing count.
Within matched pairs the history-only predictor ties. Give it half credit,
score the ordered rule 1 for a win, 0 for a loss and ½ on outcome ties.
Shuffle order by swapping the two counts independently within each chain,
keeping times, composition, pressure and histories frozen. Under fair swaps
the expected ranking credit is exactly ½ including tied predictions. This
is a broken-link benchmark, not an exchangeability claim. Average within
date then equally over dates. No score for empty sets. Also give the number
of distinct dates with any discordant edge even before greedy selection.

**What could this study detect?** A useful exploratory difference is ≥10
percentage points in persistence (one more stay per ten matched pairs),
positive after dropping the largest day, with one-sided exact sign tail ≤.05
among non-tied date differences under independent fair signs. Even perfect
direction needs five dates (1/32 vs 1/16 at four). The paired subset has
at most four dates with usable roles per #3074, so it cannot clear this
gate. An opposite or zero difference misses the directional prediction.
Insufficient comparisons or fewer than five informative days leave the
question unresolved. This audit measures whether there is any comparison
to learn from, not sensitivity to a missing response. No listener check.

Run `python3 -I experiments/surface-order/score.py D` with D/retag.csv
and D/S06 as above. Independently rebuild the decisive support count from
source locators. Record exclusions and counterexamples. No source rows shared.

### Coding note, 27 December, before outcome scoring

The acoustic file manifest selected 15 pressure records. Interpret “since
last ≥50 m” relative to t−1, so age ≤60 includes t−61. Count end ages
exactly 60 in the recent minute. Drop B windows touching both sides of the
091a gap, including t=6432. Rank the stages by applying B pressure matching
before call history. The largest day is defined by the number of scorable
B windows. Give a descriptive upper bound before applying the 271 s guard
by also showing same-tag comparisons without spacing. Each case locator
uses the line of its second coda. In the paired subset the A pressure check
runs at the local decision (end floored +2), with no A outcome.
