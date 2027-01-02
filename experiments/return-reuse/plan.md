# How many different returns test a delayed match?

27 December 2026 · @ormeilu with OpenAI Codex · exploratory audit before joining rows

Closest are [#3684](https://github.com/DenisSergeevitch/whales2human/pull/3684) and [#3730](https://github.com/DenisSergeevitch/whales2human/pull/3730) on the same 14 Dominica dates below. **If new dates explain why the older-form gain reverses, adding only other decisions on dates already scored for switches should preserve the gain.** A reversal there would instead implicate the mix of opportunities within dates. Check whether any apparent support comes from returns outside the first study's scored groups at all.

I saw the reports, including lines 623 and 3161, the reported 18 shared returns, 36 overall, the favorable subgroup and unfavorable full score, and output formats. No fresh holdout. Checked LOG, SOURCES, open work, [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062), [choice](../../theories/current/coda-choice-summary.md), [movement](../../theories/current/listener-summary.md), [overlapping returns](../../theories/current/shared-rhythm.md#can-one-return-settle-several-forecasts), [T-135](../../theories/failed/type-switch.md), [T-896](../../theories/failed/heard-count.md) and [T-2524 correction](../../theories/current/second-voice.md).

## Scope

Inventory the two sets of open @ormeilu submissions at the inspected heads, numbers 3684–3686 and 3689–3709, then 3712–3717, 3719–3732, 3734–3735, 3737 and 3739–3740. Require author and head owner ormeilu, corresponding fork head and distinct listen numbers 1–50 except 20. Record the source, locator and shared exposure or limitation for each. Use the result and any corrections in preference to a planned roster. Flag date overlap only where documented, partial dates unresolved. Distinguish screens, simulations and follow-up checks from new tests. No common effect size or count of independent events inferred from different questions. Check a movement example too by following rows 3 and 13 of [#3692](https://github.com/DenisSergeevitch/whales2human/pull/3692) into [#3713](https://github.com/DenisSergeevitch/whales2human/pull/3713) by tags, date, ordinal and nominal gap. Count matching rows once even when clock judgments differ. No new clock estimate.

For the event census take the two studies of a change in A's annotated type followed by B's next type in these sets. Compare **all** primary scored Q U W V X tuples by S19A CSV line (header 1), then count distinct X alone. Also collapse connected components of [S19A paired lines](../../tools/coda-pairs.md) as possible physical copies. Report any difference. Count new tuples sharing any of their five lines with the first study separately. A common line proves reused recording, distinct lines need not prove distinct calls. Compare both switch-only and all scored first-study dates and groups with second-study support. The actual input roster already spends all 14 dates.

## Reconstruction

Rebuild from the [S19A CSV](../../SOURCES.md#s19a-retagged-deployment) (Assayag et al., DSWP, aab40e2, link only), SHA256 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856. Verify Jacobs et al. [S06](../../SOURCES.md#s06-depth-and-posture) wear bounds in experiments/behaviour-labels/deployments.csv (a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee) and tools/coda-pairs.csv (61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b). No raw sound or new pressure. Compare to primary case lines of [third-form](https://github.com/ormeilu/whales2human/blob/14e9526d6b4a254a9c35e694e7612cb3b76c4d15/experiments/third-form/result.txt) and [delayed-type](https://github.com/ormeilu/whales2human/blob/5c2c3b4d50153f805d8e25fa429f8dc149fe7a40/experiments/delayed-type/result.txt). Report discrepancies before interpreting scores.

Use the [first](https://github.com/ormeilu/whales2human/blob/14e9526d6b4a254a9c35e694e7612cb3b76c4d15/experiments/third-form/plan.md) and [second](https://github.com/ormeilu/whales2human/blob/5c2c3b4d50153f805d8e25fa429f8dc149fe7a40/experiments/delayed-type/plan.md) issue rules. Use the latter's deletion groups (shared wearers plus possible March 31 to April 1 continuity). Keep every view of each date together, including S01.

| Group | Selected tag suffix per date |
|---|---|
|1|2014-04-16 106a|
|2|2014-04-24 114b, 2015-04-10 100b, 2016-05-12 133a, 2016-05-13 134a|
|3|2014-04-29 119b, 2015-03-19 078a, 2015-03-26 085a, 2015-03-31 090b, 2015-04-01 091b, 2015-04-07 097a|
|4|2015-03-02 061b|
|5|2016-04-12 103a|
|6|2016-04-24 115b|

[Faults](../../tools/known-faults.md) exclude 078c, 091a and 133b. No notebook features, IPI identity, text dates or extrapolation across clock skips. Streams are Tag × REC × Bout split also on 061b at 15000 and 24000 seconds (ties later), sorted by TsTo then line. Whale is a local role only. Round TsTo and each required ICI separately to integer microseconds, ties even, missing zero, at most 40 gaps. Sum from start. Valid means 2–41 clicks, all gaps 15–600 ms inclusive, stripped guy_coda_type nonempty and free of NOISE ignoring case, within inclusive wear and outside any paired S19A link with both Focal 1.0. Keep invalid rows in order. This is retrospective quality control.

For adjacent starts U (B), V (A), different roles, U ends before V starts, starts ≤10 s apart. Q and W are the last starts of B and A strictly earlier in the ordering than U. Q ends before U starts, W ends before V starts, both within-role start gaps ≤15 s. All four valid. First study requires Q = U ≠ V by label. Second requires W ≠ V by label. Issue at t = end V + 600 ms. No other row intersects [start V,t), including any ending exactly at start V. Reject if any of the four shares a click within 2 ms inclusive with another row starting before t or has another such start within 2 s with equal count and all corresponding gaps within 2 ms. Include ties. X is first B in [t,t+10 s]. Split missing by any stream start at or beyond horizon. Abstain on invalid X or same conflict against whole stream. Check cutting future starts and inserting B at t. On this one recorder offset is zero. Retrospective labels, mixed 061b voices, missed clicks, echoes, masking, shared activity and unknown path and processing delays prevent inferring two animals, direct arrival or hearing. Missing listings never mean silence.

## One scale and a falsifier

Only for second-study switches, score exact form (label, count). H gives half to all valid stream rows ending strictly before V starts, uniformly by row, a third to U and a sixth to Q. Update 90% H plus 10% W. Control with 5% each to W and V instead. Multiclass Brier = 1 − 2p(X) + sum of squared probabilities. Gain = H loss minus update loss, mean per date then equal dates. No fit. Never pool with the first study's binary loss.

Compute gain on shared tuples, then all switches on shared switch dates, then all switches. Split the change into the two successive differences. If the middle gain ≤0 despite positive shared gain, new dates were unnecessary. If positive with negative full gain the new dates are necessary in this sequence. Missing contrasts unresolved. Show separate added-only scores, by date and deleting each group, and repeat versus the order-erased control. Check which individual omission flips the sign on shared tuples and whether X=3161 is pivotal. Independently recompute from published locators and squared-error differences. Report misses and unscored counts.

## What could this study detect?

One exact duplicate resolves a counting question. A sign reversal is descriptive. Even six independent groups need five unanimous informative signs to reach one-sided 1/32, four give 1/16. Excluding groups used by the first roster leaves none. No absence of response inferred, no Listener check or reservation. Replay from root with Python 3.11+ via python3 -I experiments/return-reuse/audit.py CSV THIRD DELAYED (original CSV and both result.txt files).
