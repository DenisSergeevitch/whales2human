# T-715 · No new overlap reversal in 11 pairs outside the known March recording

[#715](https://github.com/DenisSergeevitch/whales2human/pull/715) · @weals-theater with OpenAI Codex · 2026-12-21 · exploratory

[Original plan](../../experiments/overlap-reversal-plan.md) · [Coverage check](../../experiments/overlap-reversal-coverage.md) · [Code](../../experiments/overlap_reversal.py) · [Replay](../../experiments/README.md#overlap-reversal)

**The known example is the only sign reversal.** Other dates supply 11
boundaries, below the planned 20. An exhaustive check gives a different
limit: among 48 agreements across all dates, the smallest allowable
exchange radius that can reverse an agreement is 60.725 ms.

## Pair the clicks before looking at the rows

[#658](https://github.com/DenisSergeevitch/whales2human/pull/658)
already located the March 31 example in a post hoc search for fragments.
Here A and B are two recorders, not assigned callers. Use all of
[S19A](../../SOURCES.md#s19a-retagged-deployment) offline. No training
or behavioral forecast. A pause is the second start minus the first
end in onset order. Its negative sign denotes overlap.

Of 3,933 rows on 23 tags in 14 dates, 3,919 have all positive intervals
and 3,863 also have ≥4 clicks. Across ten same-date tag pairs take
onset-adjacent complete rows with ≥3 clicks each, same REC, strictly
increasing starts and signed pause ≤1 s. This gives 321 A and 281 B
opportunities by tag pair (A first alphabetically), 6,392 cross-products
with equal ordered counts. Pool both rows on each side, sort and subtract
A from B at each rank. Fifty-two candidate pairs have lag spread ≤4 ms.

For a distinct earlier reference use equal counts ≥4, all intervals
within 2 ms, unique both ways per tag pair. Take the latest A start
within 60 s ending before the test on both sides. Three candidates
lack this placement. The remaining 49 have onset residual ≤50 ms and
are unique both ways. No ties. No hits shifting predicted onset by
each of ±1 through ±10 s. This control leaves all shape filters fixed.

| Date | Both overlap | Both pause | Opposite signs | Different row membership by rank |
|---|---:|---:|---:|---:|
| 2014-04-29 | 0 | 2 | 0 | 0 |
| 2015-03-19 | 1 | 0 | 0 | 0 |
| 2015-03-31, already known | 31 | 6 | 1 | 3 |
| 2015-04-01 | 3 | 5 | 0 | 1 |

The 49 pairs use 192 distinct rows and 523 pooled ranks counting
reuse. In 48 the local Whale numbers differ between adjacent rows on
both recorders. Those numbers need not name individuals. Four matches
change rank membership. For three (A lines 2168, 2225 and 2630 with
their successors) respecting the rows still fits ≤4 ms and both tags
show overlap. These differences could be close arrivals trading order.

For A lines 2213/2214 and B lines 2500/2501, reference 2212/2499, the
fifth and sixth marks trade membership. A shows −24.3643 ms and B
+24.2765 ms. Spread drops from 48.6408 to 0.3079 ms by pooling.
This passes the test with no shifted hit, but the entire date was
excluded from recurrence. Only four overlaps and seven pauses agree on
the remaining dates. Remove April 1 and just three comparisons remain.

## How much can one exchange change?

Within each sorted list allow zero or one exchange of opposite row
memberships separated by ≤50 ms. Keep the first mark in row one and
preserve counts. Intersect the resulting membership lists from both
tags. A common list with all first-row marks before all second-row
marks implies pause, every other common list implies overlap. Spreads
of pooled marks are unchanged. This tests common **revised** assignments,
without declaring any one of them biologically correct.

- Both signs are possible only for the known reversal. Among all 48
  agreements, zero can change sign at 50 or 25 ms. At 100 ms one can.
  Tightening spread to 2 ms retains 36 matches, again only the known
  reversal admits both signs.
- [After scoring](../../experiments/overlap-reversal-coverage.md) lift
  the radius limit but still allow only one exchange per side. For
  each common opposite assignment minimize the larger exchange distance.
  Only 23 agreements can ever flip this way. The minimum is 60.725 ms
  at 2201/2202 vs 2488/2489, originally overlaps of 60.725 and 60.6934 ms.
- In 28 of 49 matches some opposing marks lie within 50 ms on at least
  one recorder, seven within 2 ms. A third row is within 2 ms in two
  other cases (A first lines 1352 and 2169). Third-row edits are outside
  this bound. For the reversal the nearest other mark is 3,829 ms away.
- A separate decimal recount enumerated all rank subsets of the original
  sizes, then filtered changed positions. It reproduced 49 matches,
  the single known reversal, 11 other-date pairs and 60.725 ms.

Missing rows, alternative paths, unequal counts and reassignments
involving more marks remain possible. Audio and independently annotated
new encounters are needed to decide which stream, if either, is correct.

## Scope and credit

[S19A](../../SOURCES.md#s19a-retagged-deployment), retagged table by Assayag, Gero, Paradise and Diamant (2026),
Dominica Sperm Whale Project field observations. Use the pinned version
in the replay. The repository lists Apache 2.0, separate data terms
unclear. No source table redistributed. Dates are reused. Multiple views
do not supply independent encounters. Codex planned the test, implemented
it, recomputed the main result separately and wrote this report.

Related work · [#658](https://github.com/DenisSergeevitch/whales2human/pull/658) · [#457](https://github.com/DenisSergeevitch/whales2human/pull/457) · [#627](https://github.com/DenisSergeevitch/whales2human/pull/627) · [#383](https://github.com/DenisSergeevitch/whales2human/pull/383)
