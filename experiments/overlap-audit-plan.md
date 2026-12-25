# Can a click counted in two calls explain the failed interruption test?

@Waland2 · Codex · 2026-12-20 · exploratory follow-up to
[T-11](../theories/failed/overlap.md). I have read the original plan,
code, examples and scores (12 vs 12 of 24 tagged pairs, 120 vs 125 of
181 birth pairs), the three reported internal zeros and
[#159](https://github.com/DenisSergeevitch/whales2human/pull/159) on
timing-derived birth labels. I have checked file availability, hashes
and CSV headers. No new collision or filtered scores examined.

## Freeze the question

At click k of a regular B train, does another train A starting in the
last gap predict a >20% change in B's next gap relative to the mean of
its last two? I suspect ambiguous entries dilute a positive difference.
The rival is a natural tempo change at the same position, or one set of
clicks grouped multiple ways. Keep the [original matching, missingness,
earlier and 50 ms checks](overlap-plan.md) and both sides of each
original pair fixed. The control matches recording, B role, k and both
gaps, with no marked entry in that gap. Controls may be retrospective.

Use [S01](../SOURCES.md#s01-dominica-dialogues) and
[S04](../SOURCES.md#s04-may-recordings) exactly as T-11, including its
cross-tag wearer check. No spent dates or fitting. Keep the 17
[S05](../SOURCES.md#s05-birth-encounter) segments separate for matching,
one event for interpretation. There B is a row, never a known whale.
Attribution and click times are conditional on annotations. No inference
of silence, a direct path, hearing or causality.

## Challenge attribution before interpreting a miss

1. Per recording reconstruct timestamps as in T-11, at integer ns.
   Count repeated times across rows, whole duplicates and pairs sharing
   ≥3 distinct marks. Check for a common prefix with different next
   clicks. Use nonzero relative offsets ±1 to ±10 ms in 1 ms steps
   between rows as decoys, preserving entire trains. A shared time alone
   could be coincidence. Report locators and check the strongest examples
   by separate arithmetic. Never silently assign a shared click.
2. Primary audit on the original pairs, no replacement. Abstain if
   another row marks A's first click within 2 ms through B's decision
   (same tolerance as for B). Count exact ties separately. Compare
   break rates, discordances and original vs retained estimates. Then
   as a retrospective stress test exclude any pair where A, B or
   control shares even one exact time with another row anywhere in the
   recording. Do not use future marks to claim a live prediction.
3. Give date-balanced tagged differences, exact date sign flips and
   leave-one-date sensitivity. For S05 pool pairs as before, drop each
   segment and bound missing continuations. Retain T-11's shifted-entry
   placebo. A rescue requires the original ≥10 percentage points,
   ≥30 complete pairs on ≥4 tagged dates and all original guards.
   Nonpositive excess fails on that sample. Otherwise inadequate support
   is inconclusive. S05 alone cannot rescue the rule. Independently
   reconstruct the decisive pairs and collision counts.

Replay with Python 3.11+, xlrd 2.0.2 and [pinned inputs](inputs.sha256).
Run `python3 -I experiments/overlap.py "$D" --details` then
`python3 -I experiments/overlap_audit.py "$D" --details` for counts
and pair dispositions, including missed breaks. Any further analyses
will be logged separately. The next test needs independent source
assignments and blind continuation marks on new days.

## After the fixed-pair screen, before rematching

All 24 and 181 complete pairs survived. In S05 I found 140 row pairs
sharing ≥3 times at zero offset, none at the 20 decoy offsets. Six
rows have the same five times. Such rows can remove one another
*before* matching, by making each prefix look crowded. Stress-test
selection on S05 only. Rerun the same matcher separately after

- keeping the first, then the last row per identical full time vector
  in each segment (different label choices),
- withholding every row sharing any timestamp with another row.

Keep the original labels, even when a number is skipped. Count changed
complete matches and both break totals. To isolate the dependence on
the label column, also ignore role numbers for S05 on the **original**
rows. Use any other row's start and match controls irrespective of
label. Compare to a one-second earlier shift of starts within each
segment. No post hoc check can qualify as a new recipient test.

As a check on the endpoint itself, count pairs with identical starts
and ≥3 identical initial clicks whose first divergent next gaps give
opposite break labels after a regular prefix. Ignore other rows' marks
only for this diagnostic. Such alternatives cannot both be trusted as
a unique continuation. Verify the timestamp count with decimal sums
rounded only after accumulation and check the release against the
supplementary workbook if available.

## Direct consequence for another use of the same marks

After seeing the opposing break labels in rows 2005 and 2006, I
noticed that these rows share a long ending as well. Before computing
affected counts, trace this specific data problem through the linked
[F03](../theories/failed/one-click-left.md) and W01 birth table.
Keep the original scores. Count shared timestamps among forecast
rows, including the same trigger and end. As a retrospective bound
on dependence, withhold **all** rows sharing any time in the segment
before eligibility and peer matching, as in the T-11 challenge.
Recompute the birth counts and same-day comparison without changing
the rule. No other recordings or new biological claims. This cannot
change the Pacific test. This is a downstream data audit, not a new
test of the ending hypothesis.

## Challenge exact equality

The rematch after withholding 312 S05 rows gave 121 vs 126 breaks
in 183 pairs. F03 fell from 42/84 to 38/79. Inspecting those five
withheld forecasts showed nearly coincident marks in rows 4792–93,
which share only their start exactly. Before a systematic scan,
repeat the full-row screen on the **fixed** T-11 matches, adding
rows paired with any other row on ≥3 distinct clicks within T-11's
2 ms tolerance. Match in time order, one to one, within recording.
Use offsets ±20 to ±200 ms in 20 ms steps for comparison. Report
the effect on the S05 ending counts as well. This deliberately broad
flag can discard independent calls. It cannot adjudicate echoes or
prove duplication. Keep all earlier results.
