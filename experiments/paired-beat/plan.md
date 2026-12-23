# T02 · Can the second tag place a missing search click to 5 ms?

@Dmitlaw with OpenAI Codex · 22 December 2026 · exploratory measurement test

[PR #832](../../theories/failed/missed-search-beat.md#do-both-devices-even-show-the-gap)
found central marks in eight of eleven linked natural doubles, with zero
links on the two devices of 248. We share 248, 241, 215, 119, 061, 090 and
140. Hiding a known mark distinguishes accurate time transfer from merely
finding something near the middle of a regular rhythm. The earlier study
matched both flanks of natural gaps. Here only the left flank sets the lag.

## Records and scope

Rebuild from the full [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
`clall.txt`, SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`
after any decompression. Sort distinct `sss` seconds per tag from first
through last listed time, nearest integer ns (ties to even), first row on
ties. Use every mark, including rapid ones. Ignore depth. No silence or
continuity assumed. Both directions and all recordings of a deployment
stay together across midnight. No training or unexamined reserve.

| Role | Deployment date | Pair | Seconds added to second list |
|---|---|---|---:|
| Same animal control | 2019-09-05 | sw19_248a/b | 6587.0014 |
| Other pair | 2019-08-29 | sw19_241a/b | 4230.11 |
| Other pair | 2021-08-03 | sw21_215a/b | 13570.05 |
| Other pair | 2014-04-29 | sw14_119a/b | 1870.17 |
| Other pair | 2015-03-02 | sw15_061b/c | 3833.84 |
| Other pair | 2015-03-31 | sw15_090a/b | 1449.72 |
| Other pair | 2018-05-20 | sw18_140a/b | 2093.46 |

Take [E5's offset](../thirty/scores/e5.txt) for 248 and the two-list
[shared-run offsets](../next_click.py) for the other six, excluding 078
and 091 with uncertain clocks. No partial dates, extra microphones or
unlinked tags. Tag years and days of year label the entire deployments.
S300T aliases S429C. Group Norway with the S160W views and Dominica with
any S01/S06/S19A/S04 views. Only the first three dates are outside
[my previous PR](https://github.com/DenisSergeevitch/whales2human/pull/1703).
I inspected prior summaries, clock results, source metadata, hashes and
field assignments before this plan, no new mask scores. These records
are already used in the project.

[S164F](../../SOURCES.md#s164f-double-deployments) Table 3.1 and Figs 3.5,
3.8 identify two wearers on 241 and one on 248, where a detached early.
Use the whole listed spans without assuming continuous attachment. A and
B below mean recording lists. No assigned caller, recipient, behavior
or arrival at an ear. Different whales can record the same sound. A
short stable differential delay could include travel time or echoes.
This is reconstruction once the right edge is known, never a live forecast.

## One hidden mark at a time

1. B is the target. For every six consecutive B marks ending at t,
   use [#832's rhythm](../../theories/failed/missed-search-beat.md).
   Each of the five intervals must be in [0.25, 1.5] s and within
   20% of their median P. In the mask test take the **second** next B
   mark r and hide the first next mark entirely. Require r−t in
   [1.8, 2.2] P. No condition on the hidden time. Evaluate each mask
   in isolation, regardless of overlapping histories. Separately apply
   the same procedure with the **first** next mark as r to describe
   natural doubles. Count short histories, irregular ones, missing
   endpoints and out-of-band endpoints. All boundaries inclusive.
2. On A seek six consecutive marks ending within ±3 s of t on the
   nominal clock. Subtract the corresponding B times. Require all six
   differences within 3 ms of their median L (mean of the middle two).
   Require exactly one qualifying run. Report unlinked and ambiguous
   windows. Subtract L from A to put it on the local B clock. For
   wrong clocks add −120 and +120 s to A separately before matching.
   Count unique links on identical B windows, including links at record
   edges, even if A ends before the missing beat. This retrospective
   search sees the nearby A list. No later B time contributes to L.
3. On each unique link set M = (t+r)/2. With exactly one corrected A
   time in M ± 0.2 P, copy that time. Otherwise abstain and keep M.
   Compare with always using M, and with reflecting the copy across
   M (2M minus copy) with identical fallback. Reflection preserves
   offsets and availability while reversing the small timing deviations.
   Count zero and multiple candidates separately. A mask hits within
   ±5 ms of its true B time. Report hits, misses, gains and losses
   against M, including fallback on every linked mask. Also report
   the gain diluted over all eligible masks, using M on unlinked ones.
   For real doubles count proposed copies only. Never score their truth.
4. As a sensitivity, flag whether any corrected A mark is within
   5 ms of r. Show copy errors with and without this corroboration.
   Also thin linked masks in order of t within direction, taking the
   first then only those whose first history mark is strictly after
   the last retained r. No new acceptance rules from these checks.

## Decision and replay

Predict accurate reconstruction on the same-wearer control and on
other dates. Require ≥50 uniquely linked masks and ≥10 copies per
scored date, including 248 and at least two other dates, at least one
outside Dominica. Show all smaller samples. On every scored date
require fewer than 1/20 as many unique links at **each** wrong clock
as at the nominal clock. Insufficient support or clock separation
makes the test inconclusive.

Pool directions within date. The rule must get ≥90% of copied times
right and raise the hit rate on linked masks by ≥10 percentage
points against **each** comparator. Require all three margins on 248
and in the equal-date means of supported other dates, including after
dropping any one other date (no new support test on deletions).
Retire this reliability prediction if any margin fails. Show the
deletion ranges as sensitivity to dates, never an interval treating
clicks as independent. Even a pass cannot establish whether a natural
gap contains an omitted click. Independent waveform annotation of
both sides of such gaps would be the next test.

Run `python3 -I experiments/paired-beat/score.py /path/to/clall.txt`
(or a gzip copy) and independently recount from the same raw input.
Publish aggregates and case locators only.

## Additional clock check · 22 December 2026, after the primary result

The [original plan](https://github.com/Dmitlaw/whales2human/blob/118535296f5842e8a124675d512fac953e95770c/experiments/paired-beat/plan.md)
passed on linked masks (22,843 vs 12,905 hits on 248, mean gain 33.59
points over M on five other dates). The search centers come from studies
of the full lists. To test dependence on this use of later information,
rerun **only** the two Norwegian pairs with the field-log centers in
[#507](../../theories/failed/shared-span.md), adding 6586 s to 248b
and 4230 s to 241b instead. Same local alignment, both directions, masks,
natural doubles and controls. Compare counts and changes to individual
links, offers and hit status, including entries and exits. This check is
descriptive and does not change the primary decision. No results on these
alternate centers inspected at the time of this addition.
