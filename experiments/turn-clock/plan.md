# Can a third voice change the next-turn forecast in time?

26 December 2026 · @weals-theater with OpenAI Codex · exploratory

On reused Dominica dates [#2102](../../theories/failed/next-gap-order.md)
and [#1050](../../theories/failed/trio-replies.md) found recency beat
matching two or four gaps among eligible later choices. Here keep
**the same decisions from click one**, count every next mark including
the caller again, and bound how many errors could be repaired by
waiting for the pattern. Timely revisions should gain hits across
dates and annotations. A different division into calls could change
both when a forecast is possible and who appears to win.

[Parent #3048](../../theories/current/third-phase.md) examined two FORK
entries with no local match. Those sequences and earlier scores
are known. [#3200](https://github.com/DenisSergeevitch/whales2human/pull/3200)
by @v-boop-bop identified Atwood's split in [#3047](../../theories/current/third-entry.md).
Before this plan we saw the singleton and splits of both earlier
series there, changing the immediate next mark too. Checked
[#3194](https://github.com/DenisSergeevitch/whales2human/pull/3194),
[#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062),
[#2411](https://github.com/DenisSergeevitch/whales2human/issues/2411)
and [timing decisions](../../theories/current/shared-rhythm.md#when-to-revisit-a-timing-question).
This is a forecast availability audit. No holdout or inference about
a missing listener response. It cannot advance a translation check.

## Lock decisions before the next start

* [S19A](../../SOURCES.md#s19a-retagged-deployment) aab40e2, all 3,933
  rows, block by Tag, REC and integer Bout. Local role = integer
  Whale including uncertain focal flags. For [S01](../../SOURCES.md#s01-dominica-dialogues)
  7228c8e sperm-whale-dialogues.csv use REC alone, first six chars
  as tag. Match dates and [S06](../../SOURCES.md#s06-depth-and-posture)
  bounds as in [#3048](../third-phase/plan.md) via T-1632. Most
  frequent S01 catalogue date per S19A tag after removing trailing
  .0 on coda numbers and changing slashes to hyphens in dates,
  first linked on ties. Same 14 dates all spent, grouped by day,
  no training. S01 lacks 12 April 2016. FORK tags sw078a, sw085a,
  sw090b.
* Exact decimal TsTo plus positive consecutive ICI fields through
  nClicks minus one or last available, stop at first absent or
  nonpositive gap. Order by time then CSV line. Cue X is any start
  unique on its tag at t with on_whale_s ≤ t−7 and t+4 < off_whale_s.
  In this block in (t−7,t) require exactly two distinct roles other
  than X. Use their latest starts, each unique in the block at its
  time. R is the more recent, O the older. Fix them here. Earlier X
  allowed. No minimum number of clicks or required later call.
* Predict R at t. Target the very first new start in this block in
  (t,t+4]. Report R, O, X, fourth role, tied first starts, no mark.
  A hit needs a unique next start with the predicted number. Ties
  and no mark give both rules zero hits and are never read as silence.
  Keep one denominator including them. Also report conditional hits
  among R and O.
* Primary revision at click 3 of X plus 100 ms, strictly before
  the next start (ties too) and before the deadline. Both candidates'
  fixed rows must have three clicks by issue inclusive. Among the
  first k=3 clicks use the positions of interior clicks divided
  by the span, measured from the first click of that row. Pick the
  smaller sum of absolute differences to X, ties R. If unavailable
  or late, R stands. Secondary k=5 by the same rule.
* First obstacle in order. Missing kth X click, issue at or after
  four seconds, next mark already started, missing candidate prefix,
  usable. Calculate the **ceiling** for any R-to-O revision at that
  stage. Even an oracle can add only O hits among usable opportunities.
  Give the timing-only ceiling ignoring candidate availability too.

## Decision and checks

For each date divide hits gained minus hits lost by all decisions on
that date. Average equally over dates with decisions. Also pool counts.
A useful lead needs ≥0.05 extra hits per decision (one in twenty), gains
on at least three dates, positive on every single date omission and
on the matched two-table decisions in both versions. Require a gain
over always choosing the more active candidate (more starts in the
same seven seconds, ties R). Report best-case attainable date scores
and how many days could gain. Failure of this rule applies to these
marks only. If even an oracle cannot meet the date or size condition,
label that comparison unsupported. No population null or significance
test.

1. Report both k, pooled and day scores, per date, without 2 March,
   without each wearer (IDN on Focal=1), separately on FORK and
   without FORK. Distinguish cue by the wearer from wearer among
   candidates. Report the six strict cases from #3048, including
   their first following marks and readiness. A third role in a
   seven-second history can have called before.
2. Challenge margins with 0 and 300 ms, require candidate prefixes
   strictly before t, then cheat using later clicks (all three
   prefixes eventually present, keep the original target). Count
   forecasts using future information. Compare on the same opportunities
   to closer opening span alone and to sorted inter-click gaps
   divided by their sum, absolute differences and tie rule unchanged.
   Inspect the common usable subset and whether an update at 5
   rescues a wrong decision at 3.
3. Stress tests, each alone on S19A. Exclude if any two of the
   three rows have a pair of marked clicks ≤1 ms apart. Remove any
   decision with a T-865 duplicate flag on these rows (different tag,
   same day, at least one focal, equal length and gap count with
   each gap within 2 ms). Require each candidate twice in history.
   Require a new X since block start. Keep the first eligible decision
   in each block then starts at least four seconds apart greedily.
   Check 15 and 30 second histories in place of seven including on
   bound. Recompute on one tag per date (most S19A rows, alphabetical
   tie). Compare with the role following the latest earlier X in
   this block if that immediate next start was unique, strictly
   before t and one of the candidates, else R. See
   [#3066](https://github.com/DenisSergeevitch/whales2human/pull/3066).
4. Rebuild each annotation independently. Compare exact tag, t,
   X number and both ordered candidate numbers and starts. Count
   unmatched, changed next labels and changed usable stages. Repeat
   after deleting S01 single clicks. For both FORK anchors and
   Atwood inspect delays and order on both versions. Compare in order
   the clicks on S19A lines 859 and 860 vs S01 867+870 and 868+871,
   header counts as one. Recalculate the effect of alternative
   return labels on the #3048 fixed three entries and eleven controls
   using the same t, prior labels, weighting and known-outcome rule
   but matching the cue uniquely in S01 by tag, time and local
   number and looking for role 1 inside that REC. Flag missing links.
   This differs from rebuilding eligibility and from #3200's sample.
5. Truncate clicks at issue to check unchanged choices. Insert a
   start exactly at issue to verify abstention. Independent calculation
   directly from source tables. These times are annotations at one
   recorder. Receipt, identity, delay and coverage unresolved.

Run with external D containing S19A and S01 from root, Python 3.12,
`python3 -IB experiments/turn-clock/score.py "$D"` and
`python3 -IB experiments/turn-clock/check.py "$D"`. Preserve the
attempt log and any post hoc work separately.
