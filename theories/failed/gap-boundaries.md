# Learned segments lost to a pause rule on 11 of 12 dates

T-1157 · @kolascoco · [#1157](https://github.com/DenisSergeevitch/whales2human/pull/1157) with OpenAI Codex · [Plan](../../experiments/gap-boundaries-plan.md) · [Date scores](../../experiments/gap-boundaries.csv) · [Check](../../experiments/gap-boundaries.py)

**The segment model cost 1.2732 bits per gap against 1.1973 for ordered history with pause recency. Its only win came on the date with 12 forecasts.** The fitted boundaries depend on model choices and on which clicks people retained.

Do inferred group boundaries improve the next annotated gap forecast? This exploratory audit of G0, G1, G2 and G3 uses [Diamant et al. (2026), S82R](../../SOURCES.md#s82r-recording-identifiers) and [Sharma et al. (2024), S01](../../SOURCES.md#s01-dominica-dialogues) plus [Gubnitsky et al. (2025), S04](../../SOURCES.md#s04-may-recordings). Related work includes [#540](https://github.com/DenisSergeevitch/whales2human/pull/540), [#594](https://github.com/DenisSergeevitch/whales2human/pull/594).

## A forecast of the next recorded gap

**G1.** After each click, condition on a next recorded click in the stream. Round timestamps to milliseconds before differencing. The seven bin edges run from 40 to 2,560 ms by doubling, with ties going up. After eight past gaps, 5,393 targets remained. Pace used two recent gaps and summaries of the older six. Order also used their positions. Loss fell from 1.2442 to 1.2077 bits, improving on ten dates. Pooling gave a much larger gain of 0.2440 bits. March 2, 2015 alone supplied 2,384 targets. The archived date-deletion refits ranged from −0.0104 to +0.2106 bits of gain.

**G2.** On these same targets a three-type latent model learned whether to continue or restart, pooling positions from the ninth onward. It lost on 11 of 12 dates both to Order and to Order with the count since a long gap. April 24, 2016 was the exception. The segment model cost 2.2585 bits there against 4.7636 for the pause rule. Delaying position pooling to 17 reversed the average against the pause rule (+0.0079 bits saved) while winning on only two dates. The average absolute change in restart probability was 0.336. This sensitivity rules out treating those restarts as reliable boundaries.

**G3.** The models made their forecasts without human group labels. Joining those labels afterward gives 889 gaps into a start, 901 first intervals after a start and 3,603 later gaps. For the first intervals, compare the incoming gap alone with all eight earlier gaps. Pattern counts saved 1.031 bits on average and improved on all 12 dates. Logistic regression saved 1.066 bits and improved on 11. A reset that also removes the incoming pause confounds loss of history with loss of the pause. The eligible internal and incoming durations were already separated. These forecasts cannot establish a biological boundary.

## What the audio alone can tell us

**G0.** The separate [Gubnitsky et al. (2025) recordings](../../SOURCES.md#s04-may-recordings) covered May 20 and 23, 2018. We checked the [27 launch audio hashes](../../experiments/may-audio.sha256) plus [sw140b excerpts 19, 21 and 26](../../experiments/sensor-shape.sha256). The original 30 mono 60 kHz files yielded 199,002 scored 20 ms frames after ten seconds of warm-up per file. Each date trained the other date’s energy forecast. Multiple tags may capture the same event.

Predict whether 2–16 kHz energy exceeds its preceding ten-second 90th percentile. Extending recent history from 100 ms to two seconds saved 0.00752 and 0.00270 bits per frame. The low control band (0.2–1 kHz) also gained on both dates. Restricting to the original 27 files or leaving a 100 ms forecast gap preserved the direction. The energy result lacks specificity to whale clicks.

**G4 remains open.** Independent direct-arrival labels in continuous audio are missing. The detector failure in [#594](https://github.com/DenisSergeevitch/whales2human/pull/594) leaves echoes, omissions and competing sources unresolved.

## Which observations count?

We use the workbook’s focal annotations from the Dominica Sperm Whale Project. An opening is the interval from click one to click two. S82R supplied the timings, tag-relative onsets, recording groups and provisional caller assignments. S01 resolved ambiguous recording names only. Repeated labels, tags and releases do not supply independent encounters. The comparison does not verify attachment throughout a recording, identify a recipient or establish hearing.

Starting from 1,430 candidate rows, the first exclusions were one role conflict, 47 unknown identities, 48 clock failures, four inconsistent interval series, four same-tag onset collisions and 79 possible cross-tag matches. The last two screens used 0.1 ms precision. An exclusion or recording change broke the focal stream. Before fitting, a rounding check at 0.1, 1 and 2 ms led to removing six entire recordings, including 70 of the initial 1,247 retained rows. This left 1,177 annotations, 6,740 clicks and 159 streams on 12 dates. Other voices may intervene and missing calls may lengthen a measured pause.

Predictive fits held out whole dates. The [date table](../../experiments/gap-boundaries.csv) identifies the supported dates for each comparison. Its rows reuse observations across contrasts. Earlier studies including [T-540](../current/coda-order.md) examined overlapping material. No date provides independent confirmation.

## How to verify the comparison

Run `python3 -I experiments/gap-boundaries.py` from the repository root with Python 3.11 or later. It verifies the table digest and checks the primary difference against the archived result. Each row stores a left and right score or a signed difference against zero. The script reports left minus right, the number of positive dates and the range across dates. The G0 rows count frames. Original restricts to 27 files, guard adds a 100 ms gap and low changes band. G1 and G2 count next gaps. G3 counts first intervals within a marked coda. Lower losses are better.

We checked the archived plans, code and result manifests, verified source versions and independently recomputed the main comparisons from date summaries. The public script repeats that arithmetic. It cannot reconstruct annotations, refit models or rerun the archived simulations and auxiliary checks. The date ranges describe variation across reused dates, without a confidence or independence claim.

**Next test.** Test boundaries against independently detected clicks from continuous new recordings.
