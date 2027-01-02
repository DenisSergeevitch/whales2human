# Does B return to the older of A's two types?

27 December 2026 · @ormeilu with OpenAI Codex · exploratory, plan before this recount.

Closest is [#3684](https://github.com/DenisSergeevitch/whales2human/pull/3684) on the same 14 Dominica dates, where both third forms after a switch matched A's previous type (lines 623 and 3161). To distinguish delayed copying from B's own persistence and shared repertoire, **the older type must improve prediction across switches including ordinary returns, even where it differs from both recent B types and after removing the two motivating dates.**

I saw those outcomes and the published scores. [#1240](../../theories/failed/older-rhythm.md) and [#3244](https://github.com/DenisSergeevitch/whales2human/pull/3244) test opening gaps. Here forecast exact annotated form (type AND observed click count, not waveform identity) **before** the next listed B. [#1280](../../theories/failed/repeat-dose.md), [#1443](../../theories/failed/wearer-heard-type.md), [#1832](../../theories/failed/type-change-turn.md), [#3155](../repeat-order/README.md), [#3390](https://github.com/DenisSergeevitch/whales2human/pull/3390) and the [choice guide](../../theories/current/coda-choice-summary.md) motivate controlling local frequency, count and order. Checked LOG, requests in [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062), open work, input hashes, schema and label inventory. No new or reserved sample.

## Views and clocks

Use only the [S19A](../../SOURCES.md#s19a-retagged-deployment) CSV (DSWP recordings, Assayag, Gero, Paradise and Diamant, revision aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93, SHA256 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856, unclear separate terms, link only), inclusive [T-1632 bounds](../behaviour-labels/deployments.csv) derived from [Jacobs et al. S06](../../SOURCES.md#s06-depth-and-posture) a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee and [T-3074 pairs](../../tools/coda-pairs.md) 61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b. Invalidate both listed S19A lines (header 1) if both Focal fields are 1.0, as an offline quality mask.

One sw tag per date by suffix. No fitting or tuning. Bind repeated focal IDs through unused views too as in [the parent plan](https://github.com/ormeilu/whales2human/blob/14e9526d6b4a254a9c35e694e7612cb3b76c4d15/experiments/third-form/plan.md), additionally joining March 31 and April 1 for [possible continuity](../../theories/current/next-rhythm-selection.md). All S01, S06, clips, other tags and reannotations stay with their dates, no extra observations.

|Deletion group|Date and selected tag|
|---|---|
|1|2014-04-16 106a|
|2|2014-04-24 114b, 2015-04-10 100b, 2016-05-12 133a, 2016-05-13 134a|
|3|2014-04-29 119b, 2015-03-19 078a, 2015-03-26 085a, 2015-03-31 090b, 2015-04-01 091b, 2015-04-07 097a|
|4|2015-03-02 061b|
|5|2016-04-12 103a|
|6|2016-04-24 115b|

[Faults](../../tools/known-faults.md) exclude 091a, 078c and 133b. Use no IPI or notebook predictors. Whale is local to Tag × REC × Bout split also at 15000 and 24000 s on 061b (equal goes later). Use these streams throughout, sorted by TsTo then CSV line. Focal and role can reflect loudness or pool animals. No independent separation, verified direct arrival, sample rate, drift or processing bounds here. Offset zero on the same recorder. Surface omissions, activity, travel, echo and masking remain unresolved. No inference about movement, hearing or identity.

## Issue and follow-up

Adapt the parent plan and [#3192](../recheck-wearer-predecessor-form/plan.md). Convert TsTo and each of the first nClicks−1 ICI seconds separately to nearest integer microseconds, ties even, missing zero, at most 40 gaps. Cumulative sum from start gives clicks. Valid means 2–41 clicks with each gap 15–600 ms inclusive, stripped guy_coda_type nonempty without NOISE ignoring case, entire call within bounds and not disputed. Keep invalid rows in the ordering.

1. For each adjacent start pair U (B), V (A) require distinct roles, valid calls, U end strictly before V start and starts ≤10 s apart. Q and W are respectively the immediately preceding B and A starts before U. Both valid. Q ends before U starts and W before V starts, same-role start separations ≤15 s. Require W and V to have different type labels. Allow B to switch too and either A type to equal B's. Mark the parent subset Q type = U type ≠ V type.
2. Issue at t = V end + 600 ms (one maximum gap, assumes retrospective labels then available). Reject any other row intersecting [V start,t), including a row ending at V start. Among rows starting strictly before t reject if any Q,U,W,V shares any click within 2 ms inclusive with another row, or has equal count and every corresponding gap within 2 ms with another start ≤2 s away. This includes tied starts. Verify unchanged issuance and predictions deleting starts from t onward and inserting B exactly at t. Earlier overlaps may remain.
3. X = first B start in [t,t+10 s]. Split unlisted by whether any stream start reaches the horizon. Neither implies silence. Abstain on invalid X or same conflict screen against whole stream. No skipping. Count first exclusions, all dispositions by parent status and all scored line locators including misses. One decision per U.

## Forecasts on identical histories

Let F distribute unit mass equally over valid rows of all roles ending strictly before V starts in this stream, by exact form. M places 2/3 on U and 1/3 on Q (recent call twice as influential). Base H = (F+M)/2. Compare pure W, V, U and most frequent F (break ties alphabetically by label then smaller count). Score also F, M, H and three fixed updates to H, retaining 90% and giving 10% to W, V or equally to both. The last erases order within the very same switch, preserving activity, pair and both forms. The small weight tests occasional copying as in [#3378](../../theories/failed/count-at-entry.md). No future features or other-date training. Score multiclass Brier = 1 − 2p(X) + sum of squared probabilities. Mean within date, then equal dates. Report hits, date breakdown, and range of gain (rival loss minus W-update loss) deleting each connected group.

Rescore separately on the parent subset, excluding 061b (mixed voices and [lost clicks](../../theories/current/ending-sound.md)), excluding both motivating dates, neither W nor V label in Q,U, equal W and V counts, and W ending strictly before U starts. Rebuild with decision_tree_coda_type. For ending risk also require all five rows disjoint from every other row over their own closed span plus 600 ms after their end (check interval against others' actual spans, for predictors through t only, X against full stream), and X start ≥ t+600 ms. This extra isolation cannot guarantee completeness. As a separate worst case for a clipped return, keep forecasts fixed and allow each X alternatively to take any of Q,U,W,V forms with exactly one more click, even if gaps disagree. Average the per-case minimum and maximum paired gain separately for each rival. This bounds only these substitutions, not missing cues or calls.

## What could this study detect?

Retain a predictive lead only with ≥.005 lower date-average Brier than each of F, M, H, latest and order-erased updates (one aggregate squared-error unit per 200 forecasts), positive gain over H and latest after each group deletion and on every sensitivity including the lower clipping bound. Require ≥5 scored groups and both W and V hits in ≥2 groups each for primary support. Empty guards or insufficient support leave generalization unresolved. A primary loss retires this rule here. With at most six groups, even independent fair signs need five unanimous wins for a one-sided probability below .05 (1/32 vs 1/16 with four). Removing the two motivating groups leaves at most four. Signs may be dependent. No biological exclusion or Listener check is possible. This audit resolves whether the two hits buy predictive accuracy on these records. Rebuild independently from source. Replay from root with Python 3.11+ via python3 -I experiments/delayed-type/score.py "$CSV".
