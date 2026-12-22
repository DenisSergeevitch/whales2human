# T03 · Which annotated intervals enter the comparison in #173?

@aumkara · 2026-12-20 · exploratory source audit before counting.
[Issue #173](https://github.com/DenisSergeevitch/whales2human/issues/173)
describes a separate package without linking its files. We have read its
reported counts and concerns, [W01](../discoveries/closing.md), the
launch code and outcomes, [#149](https://github.com/DenisSergeevitch/whales2human/pull/149),
[#159](https://github.com/DenisSergeevitch/whales2human/pull/159),
[#107](https://github.com/DenisSergeevitch/whales2human/pull/107)
and [#167](https://github.com/DenisSergeevitch/whales2human/pull/167).
The agent has used S01 for timing forecasts, inspected both headers and
checked both hashes. No new encounter, blind test or biological claim.

The reported ratio below one on S01 might reflect a short subsequent
interval. Equally, a few runs of similar calls on one day could drive
it. Check which comparisons survive preserving the source rows and
giving dates equal weight. This tests the interpretation of a summary.
It does not test a recipient or join boundaries as in #107/#167.

1. Use only the seven [development dates](README.md#which-recordings-count)
   of [S01](../SOURCES.md#s01-dominica-dialogues) and the one
   [S05](../SOURCES.md#s05-birth-encounter) encounter. Count rows per tag
   and date. Show all S01 views for reconciliation, then use one tag per
   date (most rows; alphabetic tie break) for the primary S01 analysis.
   This avoids overlapping tag views. Show the alphabetically first tag
   per day as a sensitivity. S05: all segments, no linking across them.
   Compare the issue's 2,381 and 2,748 to the actual selections. Do not
   search arbitrary subsets to reproduce those numbers.
2. Keep every within-tag row. Separately flag equal-length calls in
   different windows of the same tag with all gaps within 2 ms. Count
   both pairs and distinct later rows. Check time separation using
   `TsTo` and overlap of annotated spans before calling anything a copy.
   Also check the published W01 count using its own cross-*tag* exclusion
   before measuring follow-up. Keep that benchmark separate.
3. Use the fixed [W01](closing.py) trigger, rounding and success (at most
   two further clicks). A **hit** means success; all other annotated
   calls are controls, including misses and abstentions. Report issued
   forecasts separately. Classify retrospectively, at the annotated end.
   Group by exact recording and local label, sort by start then CSV row.
   Interval = next start minus this end (start plus sum of annotated gaps).
   No successor means missing. Report overlaps separately; omit negative
   intervals from lag comparisons but keep direct adjacency for transitions.
   Count intervals under 0.3 and 0.6 s, list S01 hit row locators under
   0.6 s and flag chains. No audio or identity inference.
4. Divide each hit interval by the median non-hit interval in its same
   recording and label; omit groups without a positive comparison median.
   Show pooled median, contributing groups, per-date medians, equal-date
   median of medians and leave-one-date-out pooled range. Also give
   equal weight to each contributing recording-label median. No confidence
   interval or significance claim: S05 supplies just one encounter.
   The S01 shorthand “shorter” requires the pooled and equal-date ratios
   and all leave-one-date-out ratios below one. Otherwise flag sensitivity.
5. Show disjoint hit→hit and non-hit→hit transition counts divided by
   all respective predecessors with a successor. Report longest runs.
   Serial dependence rules out the proposed independent-trial test.
   Verify independently from source locators. Explain discrepancies
   rather than altering the filters. Leave any inaccessible package code,
    verifier internals and unexplained plan counts explicitly unresolved.

## Row-count diagnostic before matching gaps

The source inventory gives 3,030 development rows on 13 tags, 2,491 on
the largest views and 2,442 on the alphabetically first views. None
equals the issue's total. Seven rows contain a single click; no gap
pattern can identify them. Before matching any sequences or scoring
intervals, add one diagnostic: apply the launch cross-tag shape rule
to **all lengths with at least one gap**, in CSV order, then flag
same-tag cross-window pairs on that subset. Show totals before and after
the latter deletion, keeping the earlier CSV row. Retain all singletons,
also report what changes if empty gap vectors count as matching.
Compute transitions and interval summaries under both versions of this
two-stage filter as a reconciliation check only. This cannot identify
the missing package's actual code. The planned primary comparison stands.

## Follow-up after the first interval tables

The empty-vector version reproduces **2,748** rows (271 across tags,
11 across windows), 40/65 and 26/2,408 transitions to hits, 62 ratios
and 0.862314. Restoring those 11 rows leaves the median unchanged.
The primary one-view median is 0.873157 from 56 ratios. Two extra
checks will help interpret these numbers:

- A filter applied before looking for a successor could skip a marked
  same-label call. Compare each surviving edge to the original next
  row, keeping recording and label fixed. Count skipped successors,
  edges involving hits, and changes to the hit→hit count. Repeat the
  lag calculation retaining only exact original adjacencies, without
  linking across a deletion. Report which effect belongs to each stage.
- The non-hit count is 2,407 after excluding one overlap. We have seen
  that two are W01 misses and eight start with a call shorter than
  three clicks. Removing these would give 2,397. S05 gives 5,551,
  including five misses. Show the same accounting on both tables, as
  an explicitly post hoc arithmetic explanation only. Keep the primary
  comparison untouched. Do not claim to know the package's filters.

## Can the S05 track assignment determine which endings look short?

Follow-up after `de39d85` and [#149's correction](https://github.com/DenisSergeevitch/whales2human/pull/149)
at `311d4d01`. Following [#159](https://github.com/DenisSergeevitch/whales2human/pull/159),
the S05 labels can be reconstructed by overlap order. Treat them as
layers. The earlier analysis gave **8/77** after a W01 hit versus
**516/5,551** after another call below 300 ms, and **15/77** versus
**940/5,551** below 600 ms. I know these counts and the 20 quick
follow-ups of any label among 96 eligible rows reported by #149.
No alternative links have yet been scored here.

Can the direction reverse with all the same calls, endings, follow-up
coverage and short-interval totals? I expect a reversal to be possible
for each threshold separately. The rival explanation is that timing
alone forces the apparent excess. Keep every click and W01 decision
fixed. This is a retrospective check of the comparison in #173, never
a forecast of a return, a proposed reassignment of animals or a
change to W01's boundaries.

1. Use all 17 segments of S05 separately. For each, keep the same set
   of first rows and the same set of last rows of the published layers.
   Each other start must get exactly one predecessor, each nonfinal
   row exactly one successor, within the segment. Require strict time
   order: previous last click before next first click, in integer ns
   as above. Check that the supplied tracks are feasible. New tracks
   need not have the same lengths, numbers or first-to-last pairing.
2. **Primary:** for each cutoff, also keep the exact number of short
   links in each segment. Minimize and maximize how many follow W01
   hits. Compare fractions with the fixed hit and other denominators.
   Count a reversal only if the hit fraction can be strictly lower.
   Report separately for 300 and 600 ms; witnesses need not coincide.
3. **Stronger control:** keep *each successor start* in its original
   interval bin (<300 ms, 300 to <600 ms, or ≥600 ms) simultaneously.
   Give the same bounds. Look for an explicit small example by swapping
   two successors within a segment, keeping these bins and both links
   valid. Failure to find a swap alone would not prove invariance.
4. Report by segment, omit each in turn and check the extremes with
   another calculation. Retain the supplied counts, even if they lie
   at an extreme. A failure to reconstruct the tracks or to verify
   the bounds leaves the comparison open. A single encounter gives
   no estimate of between-encounter variation. No S01 reassignment,
   tests on new dates, cutoffs chosen from the outcome or audio claims.

## Follow-up after #167 reported the moved score

The ranges above are 1–14 and 1–22 quick returns after hits. Holding
the bin of each successor start narrows them to 8–9 and 15–15. Rows
1242 and 1243 have the same endpoints. [#183](https://github.com/DenisSergeevitch/whales2human/pull/183)
already checks shared marks. Here their tied ending changes which
predecessor gets the shorter interval.

[#167](https://github.com/DenisSergeevitch/whales2human/pull/167)
at `64c6a04c` now reports 57/76 vs 33.00 after joining on the supplied
S05 labels within 600 ms. Its retained excess is 80.4%, very close to
the 80% score criterion in [#107](https://github.com/DenisSergeevitch/whales2human/pull/107).
The planted control failed. Keep its **no verdict**. We know those
scores but have not yet linked any peer lists to alternative tracks.

Does even the score criterion depend on which rows get the short
links? Keep the launch 76 forecasts and their peers fixed. Reproduce
the S05 scores before and after the published joins. Under the same
two sets of assignment constraints above, at **600 ms only**, minimize
and maximize the retained matched excess. Check the original 80% and
half-excess cutoffs. I expect at least one feasible value below 80%.
No claim of a complete across-source test.

For every potentially affected hit or successful peer, check if every
permitted short successor would suffice to change success to failure.
If so, weight each such row by its successes as a forecast minus its
weighted successes as a peer, including all reuse. Each short link
subtracts this weight. Otherwise do not assume additivity: give only
verified examples with recursive joining. Recompute the moved scores
from the full assignments. Include a small local example if possible,
and report how much each segment can change the total, holding peer
sets fixed. Do not select or recommend an alternative labeling.

## Which links would merit a blind check first?

After scoring: the supplied score retains 144/179, the segment-total
minimum is 73/179. A three-link change in segment 292 gives 138/179.
Only segments 287, 292 and 294 can reduce the score, by at most 37,
28 and 6 sixths respectively. Row 2742 appears as a peer 20 times
and has net weight −37 sixths. Does the possibility of dropping to
half depend on changing the short/long status of one particular row?

For each nonfinal predecessor in those three segments with nonzero
weight, keep only its original side of the 600 ms cutoff in addition
to the existing segment-total constraints. Recompute the minimum
retained score, leaving all other assignments free. Report all rows
where that one restriction alone rules out reaching half, and whether
it also protects 80%. Use the same recursive check and independent
calculation. This is post hoc prioritization for audio review. A short
link is an annotation property; listening may leave its meaning open.

## What if we use the two published timing rules?

2026-12-21, after `4f1ccb2`. [#226](https://github.com/vezmenov/whales2human/blob/96148477563691255bff228b9b02aa65ccf084a7/theories/current/birth-layers.md)
now reports 68/77 unchanged next rows under first-free assignment,
49/77 under most recently freed. It counts 20/78 and 21/78 short
links after hits, versus 15/77 supplied. I read the results and
rules. These assignments also change track counts and segment totals.
They lie outside our fixed-total experiment. Do they put
[#167's matched score](https://github.com/zom-2018/whales2human/blob/64c6a04c0dcd1dda92169b8740ede5759dd11f24/experiments/moved-boundary-results.md)
below 80% without choosing links to minimize it?

I expect both to fall below 80%. A fall in expected hits from
repeated peers could offset lost forecast hits. Keep the 600 ms
cutoff and the same launch forecasts and peers. Show both contributions
and line numbers for every change. Keep the scores even if opposed.

1. Reconstruct the two rules in start then file order within segment.
   Reuse a track if its last end is no later than the new start; take
   the lowest available number or the latest such end with ties to
   the lowest number. Otherwise create the next number. Check #226's
   follow-up counts on positive intervals, including losses at ties.
2. Score each using #167's recursive joins (each additional call must
   start after the forecast; include touching endpoints). Repeat
   breaking links at zero as in #226's lag counts. Account for all 84
   forecasts and 211 peer uses, including each row's own contribution
   and repeated use as a peer. Check both ratios against 80% and half.
3. Omit each segment and its peer rows in turn, rebuilding the nearest
   peer lists for all three readings before scoring. Report the range,
   any undefined ratios, and omission of CETI23-292 specifically:
   #226 locates eight of its nine first-free changes there. Verify the
   assignments and scores separately. Same S05 encounter, exploratory,
   no independent validation of any track or change to the no-verdict
   decision. A failure to match a prerequisite leaves this open.

## Reconcile the follow-up count in #222 (2026-12-21)

The [new recount](https://github.com/DenisSergeevitch/whales2human/issues/173#issuecomment-7892891692)
reports 2,474 eligible predecessors before the disputed deletion and
2,465 after it. Extend the original row check, with these numbers and
our earlier transition counts already known. Require three clicks on
the predecessor only. Find the immediate successor in the entire
retained recording-label group, including short successors. Separate
missing, nonpositive and positive intervals. Apply the same accounting
to S05: the plan quotes 5,731 alongside 2,381 as total rows. Compare
both readings of the unit without choosing filters to fit 2,381.
Verify the counts independently. Keep the existing scores fixed.

## Can each hit have its own comparison of similar length? (2026-12-21 UTC)

Exploratory extension at `7f96c048`. I read [the P3 paragraph](https://github.com/DenisSergeevitch/whales2human/blob/e3759c7a9e43f7a378cf29425aca0d850cd96017/experiments/ending_silence-plan.md#L76-L81),
the code at `efa35555` and [#222](https://github.com/DenisSergeevitch/whales2human/pull/222)
at `4d1c0e8b`. I know the earlier intervals and the reported medians
0.871 (24/62 above one) and 1.914 (47/77). The [threshold objection](https://github.com/DenisSergeevitch/whales2human/pull/222#issuecomment-7926996746)
was withdrawn. This asks how much direct support those ratios have.
An apparent difference after matching length could depend on repeatedly
comparing many hits with the same few short or distant controls.

1. Use the same pinned inputs, W01 states and positive adjacent lags.
   Reproduce #222 on S01 (seven development dates, cross-tag only)
   and S05 (one birth encounter). Check S01 also after the 11 deletions
   and with one intact largest tag per date. No fitting. Count a W01
   hit only after its annotated end. Keep the next start of that local
   label in that recording, with no limit on gap; exclude censored or
   nonpositive lags. This test has no recipient or prospective use.
2. Compare with the median lag of ordinary or abstaining controls in
   that stream. Use all within two clicks, else all ties at the nearest
   length, minimum three clicks as implemented. Repeat requiring nine
   clicks even on fallback. For each minimum also drop the fallback.
   Finally require the full W01 opening without a trigger within the
   same two-click tolerance, no fallback. Report missing support,
   unique and reused controls, ratios and counts above one. Rescore
   the original comparison on each retained subset to distinguish
   changes in the targets from changes in controls.
3. Primary support test: with the nine-click minimum and **no**
   fallback, maximize the number of hit-control pairs using each
   predecessor once. Predict that a majority of the published hits
   can have distinct controls in each source. Half or fewer in either
   contradicts this. Also bound the number of longer hit lags over
   **all** maximum assignments. Does a strict majority have longer
   lags on S05, and at most half on S01, for every assignment? Report
   each separately: if none give that direction it fails; mixed
   outcomes or no pairs leave it open. A tie is not a longer lag.
   These are sensitivity bounds, with possible shared successors of
   one interval serving as the start of another.
4. Report each date or birth segment and omissions for the strict
   test. Show individual misses and assignments, check independently
   from the two CSVs and on small synthetic graphs. If the published
   counts or rounded medians fail to reproduce, resolve before
   interpreting. No inference of physical silence or source identity.

### Can a re-pairing alone change the majority?

The two bounds above are now known (1–3 of 5 and 4–19 of 22).
They allow the selected rows to change. Check one narrower explanation:
could two **equal-length hits** exchange their controls while every
selected row and the length differences stay the same? Require a
maximum assignment under the nine-click, no-fallback rule. Predict
that in each source one such swap can take the number of longer hit
lags from at most half to more than half. Look for an explicit example
by enumerating equal-length hit pairs and their shared control pairs.
Require an extension to maximum size with the necessary count on the
remaining rows. If no such extension exists for any candidate, the
prediction fails for that source. Check with an independent search.
This post hoc check cannot estimate how likely either pairing is.
