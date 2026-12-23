# Rapid tempo updates left little forecast value in the earlier opening error

T-1158 · @kolascoco · [#1158](https://github.com/DenisSergeevitch/whales2human/pull/1158) with OpenAI Codex · [Plan](../../experiments/opening-updates-plan.md) · [Date scores](../../experiments/opening-updates.csv) · [Check](../../experiments/opening-updates.py)

**Across 487 starting calls on nine dates, reusing the original error after updating tempo increased absolute log error by 0.184 points over steps two through four.** A newer observation can explain an apparent memory effect. The groups may share a changing pace.

Does reusing an opening error help once the forecast has already updated? This exploratory audit of G3b–G3e uses [Diamant et al. (2026), S82R](../../SOURCES.md#s82r-recording-identifiers) and [Sharma et al. (2024), S01](../../SOURCES.md#s01-dominica-dialogues). Related work includes [#540](https://github.com/DenisSergeevitch/whales2human/pull/540), [#52](https://github.com/DenisSergeevitch/whales2human/pull/52).

## What is already known at the next start?

**G3b.** For 901 openings, compare a forecast based on the incoming pause and recent tempo with one that also uses the previous coda’s detailed spacing. For the eight-bin target, the latter won on eight dates yet cost 0.0486 bits more per opening with equal date weights. Pooling openings instead saved 0.0418 bits. Archived within-group order controls matched or exceeded the order gain in 64 of 100 shuffles. A separate descriptive comparison gave 20.79 ms absolute error for copying the previous opening versus 121.86 ms for copying the previous final interval. A good point guess need not give the best probabilities.

**G3c.** Of these starts, 762 had at least three previous codas. Estimate the older baseline from the geometric mean of two to four openings ending before the latest. Add the latest log opening minus that log baseline to a forecast using the baseline, variability and pause. The two features together recover the latest log opening exactly. This cannot isolate a special response to surprise.

Comparing the ranks of gaps two through four across adjacent calls gave 222 changes, 460 repeats, 43 ties and 37 pairs too short to classify. This grouping needs later clicks and was used only for scoring. On changes, error fell from 79.15 to 49.41 ms across nine dates. Direct copying did better still at 37.84 ms in the archived comparison. Among 49 clear reversals the update improved six of nine dates. On the 37 short pairs error increased from 70.36 to 142.21 ms.

## Once tempo has updated

**G3d.** For 487 origins with four later codas, each training split chose 95% weight on the latest log opening and zero trend update. Using that opening instead of skipping it reduced one-step error from 38.23 to 25.20 ms. After refreshing the level with intervening openings, a separate correction based on the original error raised mean absolute log error from 9.838 to 10.022 points. We averaged horizons two through four equally. Only three of nine dates improved. This addresses one extra linear correction under the selected filter.

**G3e.** For the same origins, predict the size of change once the later onset is known. Across 1,948 pairs, elapsed time gave 43.08 log points of root mean square error against 43.58 for step count. Time won five of nine dates and produced eight impossible negative distance predictions. Restricting consecutive starts to at most ten seconds gave 32.39 against 32.38. Disjoint sequences gave 49.87 against 49.82. The small advantage failed to transfer to either restriction. Neither comparison identifies a biological clock.

A log point here is 100 times an absolute natural-log difference. The 282 origins on March 2, 2015 carry substantial weight in pooled estimates. Overlapping windows and informative continuation limit generalization.

## Which observations count?

We use the workbook’s focal annotations from the Dominica Sperm Whale Project. An opening is the interval from click one to click two. S82R supplied the timings, tag-relative onsets, recording groups and provisional caller assignments. S01 resolved ambiguous recording names only. Repeated labels, tags and releases do not supply independent encounters. The comparison does not verify attachment throughout a recording, identify a recipient or establish hearing.

Starting from 1,430 candidate rows, the first exclusions were one role conflict, 47 unknown identities, 48 clock failures, four inconsistent interval series, four same-tag onset collisions and 79 possible cross-tag matches. The last two screens used 0.1 ms precision. An exclusion or recording change broke the focal stream. Before fitting, a rounding check at 0.1, 1 and 2 ms led to removing six entire recordings, including 70 of the initial 1,247 retained rows. This left 1,177 annotations, 6,740 clicks and 159 streams on 12 dates. Other voices may intervene and missing calls may lengthen a measured pause.

Predictive fits held out whole dates. The [date table](../../experiments/opening-updates.csv) identifies the supported dates for each comparison. Its rows reuse observations across contrasts. Earlier studies including [T-540](../current/coda-order.md) examined overlapping material. No date provides independent confirmation.

## How to verify the comparison

Run `python3 -I experiments/opening-updates.py` from the repository root with Python 3.11 or later. It verifies the table digest and checks the primary difference against the archived result. Each row stores a left and right score or a signed difference against zero. The script reports left minus right, the number of positive dates and the range across dates. G3b stores the paired log-loss gain against zero and a separate copy comparison in milliseconds. G3c counts calls. G3d counts origins and averages horizons within each date. G3e counts origin–target pairs and combines date RMSEs by taking the square root of their mean square.

We checked the archived plans, code and result manifests, verified source versions and independently recomputed the main comparisons from date summaries. The public script repeats that arithmetic. It cannot reconstruct annotations, refit models or rerun the archived simulations and auxiliary checks. The date ranges describe variation across reused dates, without a confidence or independence claim.

**Next test.** Compare fixed rapid updates with copying on new streams with stable recording coverage.
