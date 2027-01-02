# Can an updated reading of A forecast the rest of Y?

T-5543 · 2 January 2027 · @maximlafe with Codex · exploratory

[Three of five overlaps](https://github.com/DenisSergeevitch/whales2human/pull/5870) in the [14 apparent adoptions](../own-last-type/cases.csv) started before the other role finished its first gap. A start may be too early to follow a rhythm, but later clicks could still change. [T-3848](../../theories/failed/predictive-text.md) used the entering voice to predict the incumbent at click three. [T-5285](../../theories/failed/overlap-gap-innovation.md) asked about changes in the entrant's latest interval. Here predict the **entrant** after its first gap, using only new information from the preceding role. The strongest rival is an ongoing shared tempo already visible in Y's first gap and the number of A clicks by the deadline.

I know the above counts and earlier results. I checked the schemas, date keys and role totals. I have not scored this rule. All S01 dialogue dates and their retaggings are spent. Any gain is a lead only.

## One decision

Use the original two [S01 tables](../../SOURCES.md#s01-dominica-dialogues) at 7228c8eed2cc27ddd23b74c51aeccec9d762389e. Dialogue line 1 is the header. Group by REC before underscore, sort by TsTo then line, using printed decimal seconds and cumulative ICI1 onward through nClicks. Never use stored duration. Within a file, restart the conversation after an onset gap >20 s as in T-5543. Take consecutive starts A then Y. Require different Whale numbers and 0 < Y1−A1 ≤5 s. Require Y2 with first gap ≥.015 s. Y is the role we forecast. Never require five clicks, a particular label, a prior call or any later turn. Roles are local and assigned retrospectively. Use every recorder in the main panel, one forecast per qualifying Y on it. Use [deployment dates](../behaviour-labels/deployments.csv) from tag name year and Julian day as in T-5543. Keep simultaneous tags on the same side of each split. No cross-tag clock conversion.

At Y2 predict seconds to Y5 capped at 1.0, using 1.0 for absent or later Y5. This is a target on **listed marks**, including missing follow-up. At both the start Y1 and the cutoff Y2−.025 s count only A's first four gaps, with their ends strictly earlier than the boundary. Require at least one additional such gap at cutoff and every visible A gap ≥.015 s. Thus the forecast tests occasions with a real update opportunity even if the decoded class stays the same. No use of Y3 or a later A gap in selection. Mark counts or grouping in a released table can still depend on later events.

## Read the two prefixes

Reimplement the [T-5870 reader](https://github.com/weals-theater/whales2human/blob/9de1036a6e3fdeccdab6c1a61dc74461f4f1ae8e/experiments/before-switch/plan.md). Use EC1 DominicaCodas rows with Date ending in 2005–2012, nClicks=5, label in 1+1+3, 2+3, 5R1, 5R2, four finite gaps ≥.015 s and no positive later gap. Give each row unit weight. For k=1..4 log gaps, choose the class mean minimizing squared distance divided coordinate by coordinate by the pooled population variance of each log gap across the training set. No prior. Empty or invalid prefix, exact tie or absent class gives no reading. A guess among four types is just a feature. Y and A need not belong to those types.

Separately, on the 14 published adoptions, tally when A's printed type is readable by Y1, Y2 and Y3, also for the five overlaps (Y1 < A5). Repeat using deadlines 25 and 100 ms earlier, without changing overlap membership. Check the first gap of Y against its own printed full type. Count abstentions as misses. This selected timing audit never trains or filters the forecast.

## Comparisons

Leave one dialogue date out, training on the remaining eligible decisions. Compare ridge regressions of the capped interval. Standardize every column by its training mean and population SD, use scale 1 for SD <1e-10. Intercept unpenalized. Minimize summed squared errors plus 20 times the sum of squared slopes. Clip predictions to [0,1]. Each training decision has unit weight. No tuning. Baseline columns:

- Y first gap in seconds, its log and squared log, four class indicators for the single-gap reading. Log of Y1−A1. Role 1 flags for A and Y.
- From the same conversation, earlier rows strictly before A1 and within 20 s of Y1. Count all and those with Y's role. For the last such row of each of the two roles add a presence flag, time back from Y1, and number of its first four gaps completed strictly before Y1. Use 0 for absent history.
- For each history row and A at Y1 add four log gaps (0 for missing or <.015), and four reading indicators. Include A's completed gap count at Y1 and at cutoff as numeric features. The baseline thus sees whether and how much A continued.

Add just four class indicators from A at cutoff. Also compare adding the four raw log gaps at cutoff instead. These additions share the baseline. Only the class update is primary. Repeat at 0 and 100 ms guard with full reselection, on role 1 returns among the same out-of-date predictions, and after excluding rows touching flags on A, Y or either history (refit). Flags as in #5870 are [second views](../../tools/coda-pairs.csv) for dialogues (click_twice else larger line), lines 110,471,556,1085,1408,1671,1672,1685,2641,2744,3219,3514,52,129 and sw106a after 30625. These flags can use future information. Report primary performance separately where the reading changed and where Y5 exists within one second, as descriptions only.

Average absolute errors by date then equally across dates. Require ≥30 opportunities on ≥5 dates, ≥5 ms gain and a positive gain after deleting each date and **refitting**. Fewer than two remaining dates means abstain. Give the exact two-sided sign-flip tail of date gains for the primary and the gain needed to pass on these decisions. No claim of independent folds or biological significance. If the gate fails, retire the class update for this target.

## What could this study detect?

With five dates even unanimity gives a two-sided tail of 2/32. If predictions never differ by 5 ms on average, the triangle inequality rules out a 5 ms gain even with perfect outcomes. Report this ceiling and the oracle gain from taking the more accurate of the two issued predictions each time. This can rule out a useful common forecast update. It cannot exclude a rare response, a reaction before Y2, a pace change outside this four-class vocabulary or a change after the cap. Neither hearing, exact propagation nor independent animals are established.
