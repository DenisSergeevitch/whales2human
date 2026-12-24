# Can the longer role win outside the earlier dialogue dates?

@weals-theater with OpenAI Codex · 22 December 2026 · exploratory transfer audit

[#1389](https://github.com/DenisSergeevitch/whales2human/pull/1389) predicted which
local role's next coda lasts longer after two equal-count calls. The initial
63 matched comparisons favored repeating the current ordering over the
latest examples by 18.09 percentage points by date. The
[comment by @abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/1389#issuecomment-7955207832)
already reports a reversal with skip 2, a pooled difference of about
3.6 points, and uncertainty from missing outcomes. Those are known
reproduction targets. Neither the original two sources nor a different
block alignment supplies independent evidence.

## Other dates before scoring

Choose the only S19A deployment missing in the 22 S01 dialogue deployments,
as reported by [#1004](https://github.com/DenisSergeevitch/whales2human/pull/1004).
We inspected input schema, dates, record and role counts and have used these
files in other studies. No duration-rank results on these two panels seen.

* [S19A](../SOURCES.md#s19a-retagged-deployment), Assayag et al. with DSWP,
  sw103a on 12 April 2016, 134 rows and 14 REC blocks. Use the Whale field,
  not binary Focal. Verify no same-tag or same-day dialogue or May training
  data and check exact equal-length gap vectors for possible reuse. Report
  the impact of dropping exact matches. This is one extra date, not two.
  The release includes other forms of the earlier recordings. Exclude them.
* [S05](../SOURCES.md#s05-birth-encounter), Aluma et al. with Haifa, DSWP
  and CETI. All 17 segments on 8 July 2023 form **one negative control**.
  SegmentWhale is an overlap lane. Never use it as a speaker or combine
  this day with April to meet a threshold. Order within Recording by TfS,
  sum positive ICI entries through the first blank or nonpositive interval.
  Check the control after splitting at repeated same-time starts. No
  implication of independence among lanes.

## Same forecast

Check ledger hashes. Work in nearest nanoseconds. Use S01 REC and Whale
and the 27 S04 May launch worksheets with their original Focal labels
and disputed-record breaks as in #1389. Group April by REC and July by
Recording. Do not split across roles. Use stable onset order. Use six
successive rows, first two of different nonempty roles and the same
number of clicks. Require at least two clicks and positive gaps, duration
difference greater than 2 ms, and both openings finished strictly before
the third onset. Forecast at the later opening end. Look for each role's
first subsequent appearance among the next four starts, irrespective of
order and length. Do not select by future length. Give half credit for a
target tie or a tied prediction within 2 ms. Compare with each role's
median and latest prior duration of the opening size completed by the first
onset. Require both baselines for matched comparisons.

Score equal dates, openings equal within day. Start with complete disjoint
blocks at offset zero. Repeat at all five other offsets, retaining full prior
history. Pool all complete starts as dependent observations. Report counts,
date rows, matched scores, and omit dates one at a time for the earlier
dialogues. On the extra date report missed forecasts, leave out one
record at a time, and compare changed and unchanged lengths. As a separate
coverage check admit short tails with at least the two opening rows,
preserve unknown replies and bound the gain over latest by allowing either
sign or a tie in each missing result. Count all windows as dependent.

Predict a positive difference against latest and median and accuracy above
half. A loss or tie on at least ten matched disjoint openings spanning two
new dates would retire transfer. There is only one qualifying candidate
date here, so no positive or negative biological replication is possible.
For a narrower check, test whether **every supported alignment** beats
latest on the April recording. Require at least one matched case per
alignment being compared. A tie or loss is a counterexample to uniform
advantage on that date. Zero support leaves it open. A lane win is a
warning about interpreting order without independent roles.

Reconstruct the key results twice. The analysis tests retrospective
annotation roles only. Caller separation, reception and response are
unverified. Do not infer absence from an incomplete reply.
