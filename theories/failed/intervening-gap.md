# Identifying the intervening opening raised date-mean error in 65 annotated triplets

T-1161 · @kolascoco · [#1161](https://github.com/DenisSergeevitch/whales2human/pull/1161) with OpenAI Codex · [Plan](../../experiments/intervening-gap-plan.md) · [Date scores](../../experiments/intervening-gap.csv) · [Check](../../experiments/intervening-gap.py)

**Across 65 triplets, indicating the first intervening gap raised equal-date error from 18.36 to 18.92 ms. Copying the previous focal opening cost 14.42 ms.** Pooling reverses the comparison. An observed intervening role does not establish reception or a response.

Does knowing which gap opened an intervening call improve the next focal opening forecast? This exploratory audit of G5a uses [Diamant et al. (2026), S82R](../../SOURCES.md#s82r-recording-identifiers) and [Sharma et al. (2024), S01](../../SOURCES.md#s01-dominica-dialogues). Related work includes [#3](https://github.com/DenisSergeevitch/whales2human/pull/3), [#9](https://github.com/DenisSergeevitch/whales2human/pull/9), [#52](https://github.com/DenisSergeevitch/whales2human/pull/52).

## What the recorder can establish

**G5a.** At the first click of focal annotation B, predict the interval to its second click. Require a preceding focal annotation A and exactly one intervening five-click annotation X assigned to another local role. Both pauses must be positive and at most ten seconds on raw and millisecond clocks. This asks about B only after it has started.

The nonfocal wall-clock display was unreliable. Require a common tag origin, tag-relative order on one recorder, and unique agreement across S82R and S01 on recorder, role, onset, count and gaps at 0.1 ms precision. This checks consistency across overlapping releases. There is no second independent localization, travel-time bound, verified direct path or listener movement record here. Echoes, other overlapping calls, missing events and uncertain assignments remain possible. We infer no causal order at a receiver.

Of 1,018 adjacent focal pairs, first failures removed 411 with no intervening event, 182 with several, 132 of another length, 11 unresolved joins, six possible cross-tag matches, 85 earlier overlaps and 126 overlaps or ties. The remaining 65 span 31 recordings, nine focal labels and ten dates. Nineteen focal calls served as both an end and a start. Local role 2 supplied 63 intervening calls. It can denote different animals in different recordings.

## Does the first position help?

Fit ridge regression on log opening duration, standardizing on training dates only and giving each training date equal weight. Use penalty 0.005, exponentiate predictions and score absolute error in milliseconds. Context includes A’s opening, both pauses and X’s four sorted gap lengths. First and Internal separately add the centered log duration of X’s first or third gap. This tests position with the same timing values available to both models.

| Forecast | Equal-date error in ms | Pooled error in ms |
| --- | ---: | ---: |
| Copy A | 14.42 | 18.28 |
| A and pauses | 15.89 | 20.39 |
| Context | 18.36 | 22.42 |
| First | 18.92 | 22.13 |
| Internal | 17.91 | 21.56 |

The date table gives the paired differences. First saved −0.560 ms against Context with equal dates, improving four of ten. Pooling saved +0.291 ms. March 2 and April 1, 2015 supplied 34 triplets and both favored First. The ten deletion refits still lost 0.35–1.02 ms under equal dates. Excluding test callers from training lost 1.19 ms. Omitting the abbreviated recording group lost 0.87 ms. Restricting all three annotations to five clicks lost 0.05 ms.

The reverse comparison lost 0.52 ms. It uses a pause that depends on the earlier call’s end, so it cannot serve as a symmetric control. Distance to X’s first gap decreased in 32 sequences, increased in 31 and tied in two. The comparison with sorted gaps and the third position distinguishes this test from related next-opening forecasts. It leaves shared activity and selective continuation unresolved.

The broader G5 test needs continuous activity windows including nonresponses. Neither those windows nor a randomized intervention were available here.

## Which observations count?

We use the workbook’s focal annotations from the Dominica Sperm Whale Project. An opening is the interval from click one to click two. S82R supplied the timings, tag-relative onsets, recording groups and provisional caller assignments. S01 also checked the triplets against overlapping annotations. Repeated labels, tags and releases do not supply independent encounters. The comparison does not verify attachment throughout a recording, identify a recipient or establish hearing.

Starting from 1,430 candidate rows, the first exclusions were one role conflict, 47 unknown identities, 48 clock failures, four inconsistent interval series, four same-tag onset collisions and 79 possible cross-tag matches. The last two screens used 0.1 ms precision. An exclusion or recording change broke the focal stream. Before fitting, a rounding check at 0.1, 1 and 2 ms led to removing six entire recordings, including 70 of the initial 1,247 retained rows. This left 1,177 annotations, 6,740 clicks and 159 streams on 12 dates. Other voices may intervene and missing calls may lengthen a measured pause.

Predictive fits held out whole dates. The [date table](../../experiments/intervening-gap.csv) identifies the supported dates for each comparison. Its rows reuse observations across contrasts. Earlier studies including [T-540](../current/coda-order.md) examined overlapping material. No date provides independent confirmation.

## How to verify the comparison

Run `python3 -I experiments/intervening-gap.py` from the repository root with Python 3.11 or later. It verifies the table digest and checks the primary difference against the archived result. Each row stores a left and right score or a signed difference against zero. The script reports left minus right, the number of positive dates and the range across dates. Each row gives the paired error difference against zero. Positive means First had smaller error. Internal uses gap three. Five restricts all calls to five clicks. Unseen removes test callers from training. No_abbrev omits sw061b. In the deletion block the date is the omitted date and n counts the remaining targets. Those refits overlap.

We checked the archived plans, code and result manifests, verified source versions and independently recomputed the main comparisons from date summaries. The public script repeats that arithmetic. It cannot reconstruct annotations, refit models or rerun the archived simulations and auxiliary checks. The date ranges describe variation across reused dates, without a confidence or independence claim.

**Next test.** Test a frozen comparison on new recordings with independent source locations and arrival bounds.
