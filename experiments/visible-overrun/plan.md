# If A has passed B's previous count, will B go longer?

1 January 2027 · @nadezhdaz with OpenAI Codex · exploratory audit before scoring

**Correction after scoring · 2 January 2027.** I reversed the wins and losses in the [frozen plan](https://github.com/nadezhdaz/whales2human/blob/25afc53ee3051ec38349333180e47a43cc5aadd8/experiments/visible-overrun/plan.md#L5). In [#5239](../../theories/failed/leave-five.md#what-changed-the-answer), the six-or-more versus five comparison gave **5 wins, 10 losses and 142 ties** across 157 pairs from 95 returns. The difference was (5 − 10) / 157 = **−3.18 percentage points**. B had previously given five clicks. That study counted either a shorter or a longer return as a change. Here only a longer return counts as a success. This correction affects the prior evidence only. The forecast, scoring rules and results below are unchanged.

[T-251](../../theories/failed/count-direction.md) tested direction among changes on overlapping Dominica days. On these same seven dates, we ask whether A crossing B's previous count predicts **lengthening, with repeats counted as misses**. If the effect persists within section, prior count and timing context, a local preference for particular counts alone is insufficient.

The [choice guide](../../theories/current/coda-choice-summary.md), [#3378](../../theories/failed/count-at-entry.md), [#4240](../../theories/failed/copy-weight.md), #3883, #3148 and open #5570 motivate this distinction. A short visible fragment might grow, but an excess already recorded cannot shrink without reannotation. Test that one-sided prediction across prior classes. Published results including those above seen. Checked LOG, SOURCES, open PRs and [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062) including existing Dominica inquiries. No new identified pairs used. This audit resolves whether these annotations can distinguish the direction after matching, even under the most favorable reassignment of outcomes. No listener check, power for absence, holdout or fitting.

## Reconstruct

Use [#3092 inputs and digests](../count-roles/plan.md#inputs-and-split) retag.csv ([S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag et al.) and dialogues.csv ([S01](../../SOURCES.md#s01-dominica-dialogues), Sharma et al.) outside Git. Both use DSWP recordings, separate data terms unclear, no redistribution. Pin repository ledgers and reader to base 25d66829f3d741a7d546d89e413e75c60ff6a15f. One development group per date including any simultaneous views, S06 and reannotations, individuals may recur. All sections, tag seconds, no offsets. No partial dates inferred.

| Date | S19A tag suffixes after sw |
|---|---|
|2014-04-16|106a,b|
|2014-04-24|114a,b|
|2014-04-29|119a,b|
|2015-03-02|061b|
|2015-03-19|078a,b,c|
|2015-03-26|085a|
|2015-03-31|090a,b|

Follow [#4240](../count-at-entry/weight-plan.md). Within tag and REC restore sw061b00 via unique sw061b REC at equal decimal S01 TsTo. Sort B (Focal 1.0) by onset TsTo, reject ties. A pools Focal 0.0. Build marks from onset then consecutive positive decimal ICIs until missing, zero or negative, at most min(40,nClicks−1) intervals. Classes clip to 3 through 8. At B onset t take preceding B's last mark L strictly before t. Require t−L ≤30 s. Among A marks strictly between L and t take latest (higher source line wins ties), else abstain. Check 991 returns, 547 cued. Use each row's visible count strictly before t for previous B (p) and chosen A (a). Exclude p=8 as lengthening is impossible. Cue x=1 if a>p else 0. Outcome y=1 if returning B's final listed class exceeds p else 0. Use no subsequent A marks. Check with count 4, cue 5, answer 6 (hit), cue 4 (no flag), answer 4 after 5 (false alarm).

## Try to remove the lead

In each tag × REC × p group compare every x=1 with every x=0. Win if only the former lengthens, loss if only the latter, else tie. Primary D = (wins − losses)/all pairs. Compare with zero from reallocating the same number of successes within each group uniformly. Report raw risks, dates, distinct rows, informative groups and every date deletion. For each group with n rows, m flagged and k successes, joint hits can range from max(0,m+k−n) through min(m,k). Convert both extremes to D with fixed denominators, sum numerators before division. These are sample bounds, no independent-pair p value.

Repeat separately restricting pairs to onsets ≤60 s apart, adding the [#4240 timing split](../count-at-entry/context-plan.md) to groups (last A mark at least as close to t as to L versus earlier), and dropping returns where previous B, selected A or target appears in either line of S19A tools/shared-clicks.csv, either side of S19A tools/coda-pairs.csv or line of experiments/s19a-rows/rows.csv. Bounds only for unrestricted primary and timing groups. As a specificity check rotate x forward one return cyclically within each primary group in onset order, last to first. This offline control can use later calls.

Require D ≥.05 (one net win per 20 pairs), above rotation, positive after each date deletion and in each restriction, with discordant pairs on at least three dates in primary and timing groups. Missing support is inconclusive, nonpositive primary fails the directional rule, other misses leave it unresolved. Compare the maximum to .05 even on failure. Recount via a separate implementation. Run python3 -I experiments/visible-overrun/score.py DATA.

Only recorded roles and marks. Boundaries and labels are retrospective. Filtering delay, sample precision, direct paths, echoes, duplicate views, source mixing, masking, tag release and reception at B are unresolved. Same recorder clock cannot certify order at B. Shared activity and a choice already underway remain. No use of identity numbers, IPI, sensors, unlisted silence or surface coverage. Test next with independent localized sources, bounded arrivals before preparation, continuous coverage and new groups.

## Post-score audit of March 2, 2015

1 January 2027 · The user asked why this date changes the answer. Same seven days and scores above. We have already traced the 19 losses, the repeated controls for lines 586 and 780, flagged rows and bout labels. This follow-up to #5239 and #4592 can separate reuse from counting errors if the losses survive restoring one mark per click but disappear when each return gets only one comparison. No change to the original decision.

List every losing pair by S19A target lines and reconstruct both histories. Keep the same groups and outcomes. Compare the parent, no return used twice (all maximum-size one-to-one matchings within each group, show best and worst), and matching on the target's Bout too. A return here is a target, not a whole independent exchange. Check previous B and selected A belong to the same bout as the target for surviving losses.

Rebuild all pairs after #4592 clicks only, then both repairs using the S01 clock. Compare to exclusion of whole triples touching a repair or shared mark, separately and jointly. Check the two S01 omissions from #2698 against the cutoff. Report March and the full result with and without March for each. Treat a shared mark as uncertain, not necessarily wrong. Check distinct roles only as annotations. All diagnostics exploratory, including any additional influence counts.
